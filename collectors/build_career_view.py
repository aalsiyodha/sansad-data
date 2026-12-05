"""Source-scoped political timelines and reviewed crosswalks; no inferred dates."""
import json
from pathlib import Path
from collections import defaultdict
from collectors.common import write_json
from collectors.foundation_v1 import registry

def build(people,profiles,history,memberships,reviewed):
    _,accepted=registry(people,reviewed)
    source=defaultdict(list)
    for r in history:
        k=(r["namespace"],r["source_member_id"])
        source[k].append({"event_type":"reported_legislature_term","term":r.get("term"),"house":r["house"],"party":r.get("party"),"constituency":r.get("constituency"),"source_url":r["source"],"source_blob_sha":r["source_blob_sha"],"start_date":None,"end_date":None})
    result=[]
    for p in profiles:
        k=(p["namespace"],p["source_member_id"])
        result.append({"namespace":k[0],"source_member_id":k[1],"name":p["name"],"person_id":accepted.get(k),"events":sorted(source[k],key=lambda r:r["term"] or 0)})
    current=defaultdict(list)
    for m in memberships:
        current[m["person_id"]].append({"event_type":"reported_current_membership","house":m["house"],"party_id":m.get("party_id"),"constituency_id":m.get("constituency_id"),"observed_on":m["observed_on"],"start_date":m.get("term_start"),"end_date":m.get("term_end"),"provenance":m["provenance"]})
    for row in result:
        if row["person_id"]:
            current[row["person_id"]].extend(row["events"])
    persons=[{"person_id":p["id"],"name":p["name"],"events":current[p["id"]],"reviewed_source_ids":[{"scheme":k[0],"identifier":k[1]} for k,v in sorted(accepted.items()) if v==p["id"]]} for p in people]
    return {"source_timelines":result,"person_timelines":persons,"quality":{"source_timelines":len(result),"historical_events":sum(len(r["events"]) for r in result),"person_timelines":len(persons),"complete_career_history":False}}
def main():
    data=Path("data")
    def read(n):return json.loads((data/(n+".json")).read_text(encoding="utf-8"))
    r=build(*(read(n) for n in ("people","member-profiles","historical-memberships","membership-observations","reviewed-identity-registry")))
    write_json(data/"experimental/career-view.json",r)
    print(json.dumps(r["quality"],sort_keys=True))
if __name__=="__main__": main()
