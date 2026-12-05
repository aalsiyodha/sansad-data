"""Build a measured static catalog from files actually present, never from targets."""
import csv, hashlib, json, pathlib
ROOT=pathlib.Path(__file__).resolve().parents[1]
def build(root=ROOT):
    data=root/'data'
    specs=[('members','members.json','json','RTI Wiki; official directory links','See source terms'),('people','people.json','json','Sansad Data normalization','CC-BY-4.0 for original contributions'),('parties','parties.json','json','Sansad Data normalization','CC-BY-4.0 for original contributions'),('constituencies','constituencies.json','json','Sansad Data normalization','CC-BY-4.0 for original contributions'),('membership-observations','membership-observations.json','json','Sansad Data normalization','See source terms'),('kmi-members-ls18','external/knowmoreindia/members_ls18.csv','csv','Know More India; Digital Sansad','CC-BY-4.0')]
    specs += [(f'kmi-questions-ls{n}',f'external/knowmoreindia/questions/ls{n}.csv','csv','Know More India; Digital Sansad','CC-BY-4.0') for n in range(13,19)]
    if (data/'members.json').exists():
        roster_source=json.loads((data/'members.json').read_text())['source']
    else: roster_source='Not collected'
    specs=[(i,p,f,roster_source if i=='members' else s,l) for i,p,f,s,l in specs]
    specs += [('members-csv','members.csv','csv',roster_source,'See source terms'),('identifiers','identifiers.csv','csv','Sansad Data crosswalk','See source terms'),('quality','quality.json','json','Sansad Data validation','See source terms'),('pincode-index','pincode-index.json','json','Boundary intersection; see embedded sources','See source terms')]
    specs += [(n+'-jsonl',n+'.jsonl','jsonl','Sansad Data normalization','See source terms') for n in ('people','parties','constituencies','membership-observations')]
    specs += [('standards-'+n,'standards/'+n+'.csv','csv','Sansad Data projection','See source terms') for n in ('persons','organizations','areas','posts','memberships','identifiers')]
    specs += [('standards-'+n,'standards/'+n+'.json','json','Sansad Data projection','See source terms') for n in ('popolo','membership-provenance','datapackage')]
    specs += [('standards-provenance','standards/provenance.jsonld','jsonld','Sansad Data projection','See source terms')]
    specs += [('member-profiles','member-profiles.json','json','Know More India; Digital Sansad portrait references','CC-BY-4.0 metadata; image rights separate'),('member-profiles-csv','member-profiles.csv','csv','Know More India; Digital Sansad portrait references','CC-BY-4.0 metadata; image rights separate'),('public-contacts','contacts.json','json','Digital Sansad public correspondence directory','See source terms')]
    specs += [('historical-memberships','historical-memberships.json','json','Know More India reported Lok Sabha terms','CC-BY-4.0'),('activity-ls','external/odbl/activity-ls.csv','csv','Vonter; PRS India','ODbL-1.0'),('debates-ls18','external/odbl/debates-ls18.csv','csv','Vonter; PRS India','ODbL-1.0'),('mplads','external/odbl/mplads.csv','csv','Vonter; MPLADS portal','ODbL-1.0'),('committee-reports','committee-reports.json','json','Digital Sansad; Rajya Sabha Secretariat','See source terms')]
    specs += [('legislative-model','legislative-model.json','json','Sansad Data versioned legislative projection','See source terms')]
    for path in sorted((data/'geography').glob('*/pincode-index.json')):
        specs.append(('pincode-'+path.parent.name,str(path.relative_to(data)),'json','Versioned approximate boundary intersection','See embedded source terms'))
    specs += [('party-directory','party-directory.json','json','Election Commission and public party office pages','Original factual compilation; see source terms'),('party-contacts','party-contacts.csv','csv','Public party office pages','Original factual compilation; see source terms')]
    specs += [(i,'interop/'+p,'json','Sansad Data provisional source crosswalk','See source terms') for i,p in [('interop-directory','directory.json'),('person-crosswalk','person-crosswalk.json'),('seat-crosswalk','seat-crosswalk.json'),('unresolved-profiles','unresolved-profiles.json'),('interop-quality','quality.json')]]
    for p in sorted((data/'interop/pins').glob('*.json')):
        specs.append(('pincode-prefix-'+p.stem,str(p.relative_to(data)),'json','Approximate postal boundary intersection','See embedded source terms'))
    specs.append(('portrait-references','portraits.json','json','Know More India; Digital Sansad source references','Source URL metadata; maintainer authorization asserted, not independently verified'))
    specs.append(('source-person-portraits','standards/source-person-portraits.json','json','Source-scoped Popolo Person records','Source terms apply'))
    specs.append(('membership-status','membership-status.json','json','Source-scoped parliamentary membership observations','See source terms'))
    specs += [('biography-observations','biography-observations.json','json','Know More India source profiles; derived occupation groups','CC-BY-4.0 metadata'),('biography-observations-csv','biography-observations.csv','csv','Know More India source profiles; derived occupation groups','CC-BY-4.0 metadata'),('biography-quality','biography-quality.json','json','Sansad Data measured biography coverage','See source terms')]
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
            elif fmt=='jsonl':
                with p.open(encoding='utf-8') as f: count=sum(bool(line.strip()) for line in f)
            else:
                obj=json.loads(p.read_text(encoding='utf-8'))
                count=len(obj['members']) if id=='members' else len(obj) if isinstance(obj,list) else len(obj['pins']) if id.startswith('pincode-') else len(obj['records']) if id=='public-contacts' else None
            entry.update(status='published_snapshot',records=count,bytes=p.stat().st_size,sha256=h.hexdigest())
            if id.startswith('pincode-'): entry.update(quality_status='experimental_approximate',independently_verified=False,license='Derived from GODL India postal data and DataMeet CC BY-SA 2.5 India electoral base; Unlicense supplements; see embedded sources')
        entries.append(entry)
    return dict(catalog_version='0.2',identity_status='provisional',datasets=entries,roster_status=json.loads((data/'status.json').read_text()) if (data/'status.json').exists() else None,download_policy='Resolve relative paths against the same Git commit as this catalog; main is discovery only.')
def main():
    p=ROOT/'data/catalog.json'
    tmp=p.with_suffix('.tmp')
    tmp.write_text(json.dumps(build(),indent=2)+'\n',encoding='utf-8')
    tmp.replace(p)
if __name__=='__main__': main()
