"""Conservative reconciliation: unique exact normalized name + state + LS seat, no fuzzy merges."""
import json, pathlib, re, unicodedata, collections, csv
ROOT=pathlib.Path(__file__).resolve().parents[1]
def norm(s):
    s=unicodedata.normalize('NFKC',s).casefold()
    s=re.sub(r'^(?:(?:shri|smt|dr|prof|adv|thiru|chh|com|kumari|sh|shrimat[iy])\.?\s+)+','',s)
    return ' '.join(re.findall(r'\w+',s))
def signature(r):
    st=norm(r['state'])
    st={'nct of delhi':'delhi','national capital territory of delhi':'delhi','jammu kashmir':'jammu and kashmir','keralam':'kerala','orissa':'odisha'}.get(st,st)
    return (r['house'],st,norm(r['name']),norm(r.get('constituency','')))
def label_key(r): return '|'.join(' '.join(unicodedata.normalize('NFKC',r[k]).casefold().split()) for k in ('house','state','name'))
def reconcile(old,new,registry):
    a=collections.defaultdict(list); b=collections.defaultdict(list)
    for r in old: a[signature(r)].append(r)
    for r in new: b[signature(r)].append(r)
    pending=[]; links=[]
    for r in new:
        ns=r['official_namespace']; ext=r['official_id']; key=ns+'|'+ext
        if key in registry: continue
        candidates=a[signature(r)]
        if len(candidates)==len(b[signature(r)])==1:
            p=registry.get(label_key(candidates[0]))
            if p and p not in [x['person_id'] for x in links] and p not in [v for k,v in registry.items() if k.startswith(ns+'|')]:
                registry[key]=p
                links.append(dict(namespace=ns,external_id=ext,person_id=p,method='unique_exact_name_state_seat',status='provisional_exact_match'))
                continue
        pending.append(dict(namespace=ns,external_id=ext,name=r['name'],state=r['state'],constituency=r.get('constituency'),candidate_count=len(candidates)))
    return links,pending
def main():
    data=ROOT/'data'
    import subprocess
    old=json.loads(subprocess.check_output(['git','show','HEAD:data/members.json'],cwd=ROOT))
    new=json.loads((data/'members.json').read_text())
    reg=data/'identity-registry.json'; registry=json.loads(reg.read_text())
    links,pending=reconcile(old['members'],new['members'],registry)
    reg.write_text(json.dumps(registry,sort_keys=True,indent=2)+'\n')
    # Retain historical evidence, rather than rewriting it on the next unchanged run.
    path=data/'identity-reconciliation.json'; previous=json.loads(path.read_text()) if path.exists() else {'links':[]}
    previous['links']+=links
    previous['pending']=pending
    path.write_text(json.dumps(previous,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__': main()
