"""Generate a review queue, never promote a candidate to a verified identity.
A reviewer must supply independent evidence and explicit decisions.
"""
import json
from pathlib import Path
from collections import Counter

def build(people, crosswalk, reviewed=()):
    rejected={(r['namespace'],r['external_id'],r['person_id']) for r in reviewed if r.get('review_status')=='rejected'}
    verified={(r['namespace'],r['external_id']) for r in reviewed if r.get('review_status')=='verified'}
    crosswalk=[r for r in crosswalk if (r['namespace'],r['external_id'],r['person_id']) not in rejected and (r['namespace'],r['external_id']) not in verified]
    ids={p["id"] for p in people}
    if len(ids)!=len(people): raise ValueError("duplicate person IDs")
    keys=Counter((r["namespace"],r["external_id"]) for r in crosswalk)
    targets=Counter((r["namespace"],r["person_id"]) for r in crosswalk)
    namespaces={}
    for r in crosswalk:
        namespaces.setdefault(r['person_id'],set()).add(r['namespace'])
    queue=[]
    for r in crosswalk:
        if r["person_id"] not in ids: raise ValueError("orphan crosswalk")
        key=(r["namespace"],r["external_id"])
        ambiguous=keys[key]!=1 or targets[(r["namespace"],r["person_id"])]!=1
        queue.append({"namespace":key[0],"external_id":key[1],"candidate_person_id":r["person_id"],
          "candidate_evidence":r.get("method"),"source_url":r.get("source"),
          "review_status":"ambiguous" if ambiguous else "needs_independent_evidence",
          "cross_namespace_review":len(namespaces[r["person_id"]])>1,
          "decision":None,"reviewed_by":None,"reviewed_on":None,"evidence_urls":[]})
    return sorted(queue,key=lambda x:(x["namespace"],x["external_id"],x["candidate_person_id"]))

def main():
    root=Path("data")
    rows=build(json.loads((root/"people.json").read_text()),json.loads((root/"interop/person-crosswalk.json").read_text()),json.loads((root/"reviewed-identity-registry.json").read_text()))
    out=root/"experimental/identity-review-queue.json"
    out.parent.mkdir(parents=True,exist_ok=True)
    tmp=out.with_suffix(".tmp")
    tmp.write_text(json.dumps(rows,ensure_ascii=False,sort_keys=True,indent=2)+"\n",encoding="utf-8")
    tmp.replace(out)
    print(json.dumps({"review_candidates":len(rows),"status":dict(Counter(r["review_status"] for r in rows)),"verified":0},sort_keys=True))
if __name__=="__main__": main()
