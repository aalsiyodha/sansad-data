"""Build a measured static catalog from files actually present, never from targets."""
import csv, hashlib, json, pathlib
ROOT=pathlib.Path(__file__).resolve().parents[1]
def build(root=ROOT):
    data=root/'data'
    specs=[('members','members.json','json','RTI Wiki; official directory links','See source terms'),('people','people.json','json','Sansad Data normalization','CC-BY-4.0 for original contributions'),('parties','parties.json','json','Sansad Data normalization','CC-BY-4.0 for original contributions'),('constituencies','constituencies.json','json','Sansad Data normalization','CC-BY-4.0 for original contributions'),('membership-observations','membership-observations.json','json','Sansad Data normalization','See source terms'),('kmi-members-ls18','external/knowmoreindia/members_ls18.csv','csv','Know More India; Digital Sansad','CC-BY-4.0')]
    specs += [(f'kmi-questions-ls{n}',f'external/knowmoreindia/questions/ls{n}.csv','csv','Know More India; Digital Sansad','CC-BY-4.0') for n in range(13,19)]
    entries=[]
    for id,rel,fmt,source,license in specs:
        p=data/rel
        entry=dict(id=id,path='data/'+rel,format=fmt,source=source,license=license,schema_version='0.1',status='not_published',records=None)
        if p.is_file():
            h=hashlib.sha256()
            with p.open('rb') as f:
                for chunk in iter(lambda:f.read(1024*1024),b''): h.update(chunk)
            if fmt=='csv':
                with p.open(encoding='utf-8-sig',newline='') as f: count=sum(1 for _ in csv.DictReader(f))
            else:
                obj=json.loads(p.read_text(encoding='utf-8'))
                count=len(obj['members']) if id=='members' else len(obj)
            entry.update(status='published_snapshot',records=count,bytes=p.stat().st_size,sha256=h.hexdigest())
        entries.append(entry)
    return dict(catalog_version='0.1',identity_status='provisional',datasets=entries)
def main():
    p=ROOT/'data/catalog.json'
    tmp=p.with_suffix('.tmp')
    tmp.write_text(json.dumps(build(),indent=2)+'\n',encoding='utf-8')
    tmp.replace(p)
if __name__=='__main__': main()
