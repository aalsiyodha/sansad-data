"""Conservative reconciliation: unique exact normalized name + state + LS seat, no fuzzy merges."""
import json, pathlib, re, unicodedata, collections, csv
try:
    from .common import write_json, state, match_key
    from .normalize import identity_key
except ImportError:
    from common import write_json, state, match_key
    from normalize import identity_key
ROOT=pathlib.Path(__file__).resolve().parents[1]
def norm(s):
    s=unicodedata.normalize('NFKC',s).casefold()
    s=re.sub(r'^(?:(?:shri|smt|dr|prof|adv|thiru|chh|com|kumari|sh|shrimat[iy])\.?\s+)+','',s)
    return ' '.join(re.findall(r'\w+',s))
def signature(r):
    return (r['house'],match_key(state(r['state'])),norm(r['name']),match_key(r.get('constituency','')))
def label_key(r): return '|'.join(' '.join(unicodedata.normalize('NFKC',r[k]).casefold().split()) for k in ('house','state','name'))
def reconcile(old,new,registry):
    a=collections.defaultdict(list); b=collections.defaultdict(list)
    for r in old: a[signature(r)].append(r)
    for r in new: b[signature(r)].append(r)
    pending=[]; links=[]
    used=collections.defaultdict(set)
    for k,v in registry.items():
        if k.startswith('digital-sansad-'): used[k.split('|',1)[0]].add(v)
    for r in new:
        ns=r['official_namespace']; ext=r['official_id']; key=ns+'|'+ext
        if key in registry: continue
        candidates=a[signature(r)]
        if len(candidates)==len(b[signature(r)])==1:
            p=registry.get(identity_key(candidates[0])) or registry.get(label_key(candidates[0]))
            if candidates[0].get('official_id'): p=None  # changed official IDs require review
            if p and p not in used[ns]:
                registry[key]=p
                used[ns].add(p)
                links.append(dict(namespace=ns,external_id=ext,person_id=p,method='unique_exact_name_state_seat',status='provisional_exact_match'))
                continue
        pending.append(dict(namespace=ns,external_id=ext,name=r['name'],state=r['state'],constituency=r.get('constituency'),candidate_count=len(candidates)))
    return links,pending
def main():
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--old',type=pathlib.Path,default=ROOT/'data/members.json')
    parser.add_argument('--new',type=pathlib.Path,default=ROOT/'data/raw/digital-sansad.json')
    parser.add_argument('--data',type=pathlib.Path,default=ROOT/'data')
    args=parser.parse_args()
    old=json.loads(args.old.read_text()); new=json.loads(args.new.read_text())
    reg=args.data/'identity-registry.json'; registry=json.loads(reg.read_text())
    links,pending=reconcile(old['members'],new['members'],registry)
    write_json(reg,registry)
    path=args.data/'identity-reconciliation.json'
    previous=json.loads(path.read_text()) if path.exists() else {'links':[],'pending':[]}
    keyed={(x['namespace'],x['external_id'],x['person_id']):x for x in previous['links']+links}
    unresolved={(x['namespace'],x['external_id']):x for x in previous.get('pending',[])+pending}
    for x in keyed.values(): unresolved.pop((x['namespace'],x['external_id']),None)
    write_json(path,dict(links=list(keyed.values()),pending=list(unresolved.values())))
if __name__=='__main__': main()
