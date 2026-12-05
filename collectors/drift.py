"""Compare equivalent roster snapshots. Thresholds are review triggers, not legal seat totals."""
from collections import Counter
def compare(before,after,*,count_delta=15,null_delta=.02,id_removal=.02):
    def group(rows):
        result={}
        for r in rows:
            h=r.get('house')
            if h not in ('LS','RS'):raise ValueError('unknown house')
            result.setdefault(h,[]).append(r)
        return result
    a,b=group(before),group(after);findings=[]
    for h in ('LS','RS'):
        x,y=a.get(h,[]),b.get(h,[])
        if not x or not y:
            findings.append({'house':h,'metric':'missing_partition'});continue
        if abs(len(y)-len(x))>count_delta:findings.append({'house':h,'metric':'count','before':len(x),'after':len(y)})
        for k in ('name','state','party')+ (('constituency',) if h=='LS' else ()):
            p=sum(not str(r.get(k) or '').strip() for r in x)/len(x)
            q=sum(not str(r.get(k) or '').strip() for r in y)/len(y)
            if q-p>null_delta+1e-12:findings.append({'house':h,'metric':'missing_'+k,'before':p,'after':q})
        old={r['person_id'] for r in x if r.get('person_id')}
        new={r['person_id'] for r in y if r.get('person_id')}
        if old and len(old-new)/len(old)>id_removal:findings.append({'house':h,'metric':'identity_removal','before':len(old),'removed':len(old-new)})
        dup=[k for k,v in Counter(r['person_id'] for r in y if r.get('person_id')).items() if v>1]
        if dup:findings.append({'house':h,'metric':'duplicate_ids','count':len(dup)})
    return findings
