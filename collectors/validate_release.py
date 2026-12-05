"""Publication gates for roster observations, retaining previous committed snapshot on failure."""
import json, pathlib, os, datetime, hashlib, csv, subprocess
from jsonschema import Draft202012Validator, FormatChecker
try:
    from .common import write_json,write_csv
except ImportError:
    from common import write_json,write_csv
ROOT=pathlib.Path(__file__).resolve().parents[1]
def read(name): return json.loads((ROOT/'data'/name).read_text())
def validate(baseline=None):
    obs=read('membership-observations.json')
    schema=json.loads((ROOT/'schemas/membership-observations.schema.json').read_text())
    Draft202012Validator(schema,format_checker=FormatChecker()).validate(obs)
    ids={k:{r['id'] for r in read(k+'.json')} for k in ['people','parties','constituencies']}
    if len({r['id'] for r in obs})!=len(obs): raise ValueError('duplicate observations')
    for r in obs:
        if r['person_id'] not in ids['people'] or r['party_id'] not in ids['parties'] or (r['constituency_id'] is not None and r['constituency_id'] not in ids['constituencies']): raise ValueError('broken foreign key')
    prior=None
    if baseline is not None:
        prior=json.loads(pathlib.Path(baseline).read_text())
    elif (ROOT/'.git').exists():
        try:
            old=subprocess.run(['git','show','HEAD:data/membership-observations.json'],cwd=ROOT,capture_output=True,text=True)
            if old.returncode==0: prior=json.loads(old.stdout)
        except FileNotFoundError: pass
    if prior is not None:
        a={r['person_id'] for r in prior}; b={r['person_id'] for r in obs}
        if len(a-b)/max(len(a),1)>.02 and os.getenv('REVIEWED_TRANSITION')!='true': raise ValueError('Unexpected identity removals; review election/vacancy transition before publishing')
    return obs
def main():
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--baseline',type=pathlib.Path);a=p.parse_args()
    obs=validate(a.baseline)
    # A source label is only an observation key, not a verified external person identifier.
    registry=read('identity-registry.json')
    rows=[dict(person_id=v,namespace=k.split('|',1)[0] if k.startswith('digital-sansad-') else 'rti-wiki-observation-key',external_id=k.split('|',1)[1] if k.startswith('digital-sansad-') else k,review_status='source_reported' if k.startswith('digital-sansad-') else 'provisional',evidence_url='https://sansad.in/' if k.startswith('digital-sansad-') else 'https://righttoinformation.wiki/') for k,v in sorted(registry.items())]
    write_csv(ROOT/'data/identifiers.csv',rows,['person_id','namespace','external_id','review_status','evidence_url'])
    if os.getenv('RECORD_REFRESH')!='true': return
    now=datetime.datetime.now(datetime.timezone.utc).isoformat()
    payload=sorted((r['person_id'],r['party_id'],r['constituency_id'] or '',r['house'],r['state']) for r in obs)
    digest=hashlib.sha256(json.dumps(read('members.json')['members'],sort_keys=True).encode()).hexdigest()
    path=ROOT/'data/status.json'
    old=json.loads(path.read_text()) if path.exists() else {}
    status=dict(last_attempted=now,last_success=now,last_change=old.get('last_change',now) if old.get('digest')==digest else now,digest=digest,records=len(obs),previous_good_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),scope='roster; success recorded only on published validated commit')
    write_json(path,status)
if __name__=='__main__': main()
