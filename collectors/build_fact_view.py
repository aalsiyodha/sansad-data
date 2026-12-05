"""Field-level evidence view of existing source-reported profile data."""
import json
from pathlib import Path
from collectors.identity_evidence import compare

FIELDS=("name","state","constituency","party","qualification","profession","portrait_url")

def build(data):
    def read(name): return json.loads((data/name).read_text(encoding="utf-8"))
    profiles=read("member-profiles.json")
    people={p["id"]:p for p in read("people.json")}
    seats={s["id"]:s["name"] for s in read("constituencies.json")}
    parties={p["id"]:p["label"] for p in read("parties.json")}
    local={}
    for m in read("membership-observations.json"):
        local[m["person_id"]]={"name":people[m["person_id"]]["name"],"state":m.get("state"),"house":m["house"],
            "constituency":seats.get(m.get("constituency_id")),"party":parties.get(m.get("party_id"))}
    by_key={(p["namespace"],p["source_member_id"]):p for p in profiles}
    facts=[]
    for p in profiles:
        for field in FIELDS:
            if p.get(field) is not None:
                facts.append({"namespace":p["namespace"],"source_member_id":p["source_member_id"],"field":field,
                    "value":p[field],"source_url":p["source"],"source_blob_sha":p["source_blob_sha"],
                    "verification_status":"source_reported","person_id":None})
    # Current canonical observation keys are local source observations, not external identities.
    for m in read("membership-observations.json"):
        p=people[m["person_id"]]
        values={"name":p["name"],"house":m["house"],"state":m.get("state"),"constituency":seats.get(m.get("constituency_id")),"party":parties.get(m.get("party_id"))}
        prov=m["provenance"]
        for field,value in values.items():
            if value not in (None,""):
                facts.append({"namespace":"sansad-data-membership-observation","source_member_id":m["id"],"field":field,"value":value,"source_url":prov.get("retrieved_url") or prov["official_directory"],"source_blob_sha":None,"verification_status":"source_reported","person_id":m["person_id"],"observed_on":m["observed_on"]})
    for h in read("historical-memberships.json"):
        for field in ("name","house","term","party","constituency"):
            if h.get(field) not in (None,""):
                facts.append({"namespace":h["namespace"],"source_member_id":h["source_member_id"],"field":field,"value":h[field],"term":h.get("term"),"source_url":h["source"],"source_blob_sha":h["source_blob_sha"],"verification_status":"source_reported","person_id":None})
    rejected={(r["namespace"],r["external_id"],r["person_id"]) for r in read("reviewed-identity-registry.json") if r.get("review_status")=="rejected"}
    evidence=[]
    for c in read("interop/person-crosswalk.json"):
        k=(c["namespace"],c["external_id"],c["person_id"])
        if k in rejected: continue
        p=by_key[k[:2]]
        ev=compare(p,local[k[2]])
        evidence.append({"namespace":k[0],"external_id":k[1],"candidate_person_id":k[2],
            "signals":ev,"source_url":p["source"],"review_status":"needs_independent_evidence"})
    return {"facts":facts,"candidate_evidence":evidence,"quality":{"fact_count":len(facts),"candidate_count":len(evidence),"verified_links_created":0}}

def main():
    data=Path("data")
    result=build(data)
    out=data/"experimental/fact-view.json"
    out.parent.mkdir(parents=True,exist_ok=True)
    tmp=out.with_suffix(".tmp")
    tmp.write_text(json.dumps(result,ensure_ascii=False,sort_keys=True)+"\n",encoding="utf-8")
    tmp.replace(out)
    print(json.dumps(result["quality"],sort_keys=True))
if __name__=="__main__": main()
