"""Weekly official acquisition into a local, non-published staging directory.

Rights-gated: official native IDs are source observations, never automatic canonical joins.
Only aggregate QA is uploaded by CI. Do not place staging directories in the public data tree.
"""
import argparse
from collections import Counter
from datetime import date
import json
from pathlib import Path
from collectors.common import write_json,state
from collectors.foundation_v1 import registry,source_url
from collectors.identity_evidence import candidates,key
from collectors.legislatures import check_coverage,active_term
from collectors.official_evidence_report import local_rows
from collectors.official_roster_probe import acquire,official_email
from collectors.source_policy import validate,release_allowed

def cross_house_candidates(official,local,denied,accepted):
    # Weak cross-house hints only; concurrent office observations may conflict.
    by_name={}
    for p in local:by_name.setdefault(key(p["name"]),[]).append(p)
    out=[]
    for row in official:
        name=key(row["name"])
        if not name or len(name.split())<2:continue
        for p in by_name.get(name,[]):
            pair=(row["namespace"],row["source_member_id"],p["person_id"])
            if row["house"]==p["house"] or pair in denied or pair[:2] in accepted:continue
            if not key(row.get("party")) or key(row.get("party"))!=key(p.get("party")):continue
            if not key(row.get("state")) or key(row.get("state"))!=key(p.get("state")):continue
            out.append({"namespace":pair[0],"external_id":pair[1],"candidate_person_id":pair[2],
                "candidate_evidence":{"rule_version":"sd-cross-house-v1","exact_name":True,"same_reported_state":True,"same_reported_party":True,"concurrent_house_conflict_possible":True},
                "source_url":row["profile_url"],"review_status":"needs_independent_evidence","decision":None,"evidence_urls":[]})
    return sorted(out,key=lambda r:(r["namespace"],r["external_id"],r["candidate_person_id"]))

def prepare(rows,people,local,reviewed,manifest):
    check_coverage(rows)
    _,accepted=registry(people,reviewed)
    denied={(r["namespace"],r["external_id"],r["person_id"]) for r in reviewed if r.get("review_status")=="rejected"}
    normalized=[];seen=set();facts=[];contacts=[]
    for raw in rows:
        r=dict(raw)
        k=(r["namespace"],r["source_member_id"])
        if k in seen or r["namespace"]!="digital-sansad-"+r["house"].lower()+"-mpsno":raise ValueError("duplicate or invalid native identifier")
        seen.add(k)
        source_url(r["source_url"]);source_url(r["profile_url"])
        date.fromisoformat(r["retrieved_on"])
        if not r.get("source_sha256") or not r.get("name"):raise ValueError("missing source evidence")
        if r.get("state"):r["state"]=state(r["state"])
        r["person_id"]=accepted.get(k)
        r["identity_status"]="reviewed_link" if k in accepted else "unresolved"
        r["official_email"]=official_email(r.get("official_email"))
        normalized.append(r)
        for field in ("name","house","state","party","constituency","lok_sabha_number","scheduled_term_raw"):
            if r.get(field) not in (None,""):
                facts.append({"namespace":k[0],"source_member_id":k[1],"field":field,"value":r[field],"source_url":r["source_url"],"source_sha256":r["source_sha256"],"retrieved_on":r["retrieved_on"],"person_id":r["person_id"],"verification_status":"source_reported"})
        if r["official_email"]:
            contacts.append({"namespace":k[0],"source_member_id":k[1],"person_id":r["person_id"],"email":r["official_email"],"scope":"public_office","status":"source_listed","source_url":r["source_url"],"checked_on":r["retrieved_on"],"source_sha256":r["source_sha256"]})
    same=[r for r in candidates(normalized,local,denied) if (r["namespace"],r["external_id"]) not in accepted]
    cross=cross_house_candidates(normalized,local,denied,accepted)
    quality={"records":len(rows),"by_house":dict(Counter(r["house"] for r in rows)),"contacts":len(contacts),"facts":len(facts),"same_house_candidates":len(same),"cross_house_hints":len(cross),"verified_links_reused":sum(bool(r["person_id"]) for r in normalized),"verified_links_created":0,"redistribution_allowed":all(release_allowed(manifest["digital-sansad-"+h]) for h in ("ls","rs"))}
    return {"observations":normalized,"facts":facts,"contacts":contacts,"review_queue":same+cross,"quality":quality}

def main():
    p=argparse.ArgumentParser();p.add_argument("output",type=Path);a=p.parse_args()
    target=a.output.resolve()
    if target.is_relative_to(Path("data").resolve()) or target.exists():raise ValueError("staging destination must be new and outside public data")
    data=Path("data")
    def read(n):return json.loads((data/n).read_text(encoding="utf-8"))
    manifest=validate(json.loads(Path("config/source-manifests.json").read_text()))
    rows=acquire("LS",active_term("LS")["number"])+acquire("RS")
    result=prepare(rows,read("people.json"),local_rows(data),read("reviewed-identity-registry.json"),manifest)
    target.mkdir(parents=True)
    for k,v in result.items():write_json(target/(k+".json"),v)
    print(json.dumps(result["quality"],sort_keys=True))
if __name__=="__main__": main()
