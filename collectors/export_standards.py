"""Standards-oriented exports; observations are not verified terms."""
import csv, json, pathlib, re, uuid, hashlib
try:
    from .common import write_json,write_csv
except ImportError:
    from common import write_json,write_csv
ROOT=pathlib.Path(__file__).resolve().parents[1]
BASE='https://github.com/aalsiyodha/sansad-data'
NS=uuid.UUID('2144c8b4-3489-49f6-8f41-8b0ce1e2dcf2')
def dump(p,obj): write_json(p,obj)
def project(data):
    people=data['people']; seats=data['constituencies']; obs=data['membership-observations']
    persons=[dict(id=p['id'],name=p['name'],identifiers=p['identifiers']) for p in people]
    organizations=[dict(id='house:'+h,name=name,classification='legislature') for h,name in [('LS','Lok Sabha'),('RS','Rajya Sabha')]]
    organizations += [dict(id=p['id'],name=p['label'],classification='party') for p in data['parties']]
    areas=[dict(id=s['id'],name=s['name'],classification='parliamentary constituency') for s in seats]
    posts=[dict(id='post:'+s['id'],label=s['name'],role='Member of Parliament',organization_id='house:LS',area_id=s['id']) for s in seats]
    memberships=[]; provenance=[]
    for o in obs:
        m=dict(id=o['id'],person_id=o['person_id'],organization_id='house:'+o['house'],role='Member of Parliament')
        if o['constituency_id']: m['post_id']='post:'+o['constituency_id']
        memberships.append(m)
        if o.get('party_id'): memberships.append(dict(id=m['id']+':party',person_id=o['person_id'],organization_id=o['party_id'],role='Reported party affiliation'))
        provenance.append(dict(membership_id=m['id'],party_id=o.get('party_id'),observed_on=o['observed_on'],status=o['status'],source=o['provenance']))
    tables=dict(persons=persons,organizations=organizations,areas=areas,posts=posts,memberships=memberships)
    validate(tables)
    return tables,provenance
def validate(t):
    ids={k:{r['id'] for r in v} for k,v in t.items()}
    for k,v in t.items():
        if len(ids[k])!=len(v): raise ValueError('duplicate '+k)
    for m in t['memberships']:
        if m['person_id'] not in ids['persons'] or m['organization_id'] not in ids['organizations'] or ('post_id' in m and m['post_id'] not in ids['posts']): raise ValueError('broken membership reference')
    for p in t['posts']:
        if p['area_id'] not in ids['areas'] or p['organization_id'] not in ids['organizations']: raise ValueError('broken post reference')
def main():
    data=ROOT/'data'; out=data/'standards'
    tables,observations=project({k:json.loads((data/(k+'.json')).read_text()) for k in ['people','parties','constituencies','membership-observations']})
    if (data/"portraits.json").exists():
        import sys
        sys.path.insert(0,str(ROOT))
        from collectors.portrait_index import preferred_images,validate as validate_portraits
        rows=validate_portraits(json.loads((data/"portraits.json").read_text()))
        images=preferred_images(rows,tables["persons"],json.loads((data/"reviewed-identity-registry.json").read_text()))
        for person in tables["persons"]:
            if person["id"] in images:person["image"]=images[person["id"]]
        # Source-scoped Popolo persons are separate; do not pretend they are canonical people.
        scoped={}
        for r in rows:
            subject=r["subject"];k=(subject["scheme"],subject["identifier"])
            if r["reuse_status"]=="maintainer_authorized":scoped.setdefault(k,set()).add(r["original_url"])
        profiles=json.loads((data/"member-profiles.json").read_text())
        dump(out/"source-person-portraits.json",[{"id":p["namespace"]+":"+p["source_member_id"],"name":p["name"],"identifiers":[{"scheme":p["namespace"],"identifier":p["source_member_id"]}],"image":next(iter(scoped[(p["namespace"],p["source_member_id"])]))} for p in profiles if len(scoped.get((p["namespace"],p["source_member_id"]),set()))==1])
    dump(out/'popolo.json',tables)
    dump(out/'membership-provenance.json',observations)
    resources=[]
    identifiers=[]
    if (data/'identifiers.csv').exists():
        with (data/'identifiers.csv').open(encoding='utf-8',newline='') as f:
            identifiers=list(csv.DictReader(f))
    fields=['person_id','namespace','external_id','review_status','evidence_url']
    write_csv(out/'identifiers.csv',identifiers,fields)
    resources.append(dict(name='identifiers',path='identifiers.csv',format='csv',schema=dict(fields=[dict(name=k,type='string') for k in fields],primaryKey=['namespace','external_id'])))
    for name,rows in tables.items():
        fields=sorted({k for r in rows for k in r if k!='identifiers'})
        path=out/(name+'.csv')
        write_csv(path,rows,fields)
        resources.append(dict(name=name,path=path.name,format='csv',schema=dict(fields=[dict(name=k,type='string') for k in fields],primaryKey='id')))
    for resource in resources:
        payload=out/resource['path']
        with payload.open('rb') as f: resource['hash']='sha256:'+hashlib.file_digest(f,'sha256').hexdigest()
        resource['bytes']=payload.stat().st_size
    dump(out/'datapackage.json',dict(name='sansad-data-popolo-observations',title='Sansad Data provisional representative observations',resources=resources))
    dump(out/'provenance.jsonld',{'@context':{'prov':'http://www.w3.org/ns/prov#','dct':'http://purl.org/dc/terms/'},'@graph':[{'@id':BASE+'#'+o['membership_id']+suffix,'@type':'prov:Entity','prov:wasDerivedFrom':{'@id':(o['source'].get('retrieved_url') or o['source']['official_directory'])},'dct:description':o['source']['source'],'dct:date':o['observed_on']} for o in observations for suffix in (('',':party') if o.get('party_id') else ('',))]})

def export_dcat():
    data=ROOT/'data'; out=data/'standards'
    if not (data/'catalog.json').exists(): return
    catalog=json.loads((data/'catalog.json').read_text())
    datasets=[]
    for e in catalog['datasets']:
        if e['status']!='published_snapshot': continue
        uri='https://raw.githubusercontent.com/aalsiyodha/sansad-data/main/'+e['path']
        datasets.append({'@id':BASE+'#'+e['id'],'@type':'dcat:Dataset','dct:title':e['id'],'dct:source':e['source'],'dcat:distribution':{'@type':'dcat:Distribution','dcat:downloadURL':{'@id':uri},'dcat:byteSize':e['bytes'],'dcat:mediaType':{'json':'application/json','csv':'text/csv','jsonl':'application/x-ndjson','jsonld':'application/ld+json'}.get(e['format'],'application/octet-stream'),'dct:description':'Mutable discovery URL; pin the publication commit for reproducibility. SHA256: '+e['sha256']}})
    dump(out/'catalog.jsonld',{'@context':{'dcat':'http://www.w3.org/ns/dcat#','dct':'http://purl.org/dc/terms/'},'@id':BASE+'#catalog','@type':'dcat:Catalog','dct:title':'Sansad Data','dcat:dataset':datasets})

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--phase',choices=['tables','catalog','all'],default='all')
    args=parser.parse_args()
    if args.phase in ('tables','all'): main()
    if args.phase in ('catalog','all'): export_dcat()
