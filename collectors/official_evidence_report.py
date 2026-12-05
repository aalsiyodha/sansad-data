"""Compare official API observations to current local records; aggregate only in CI."""
import argparse
from collections import Counter
import json
from pathlib import Path
from collectors.identity_evidence import candidates

def read(path):
    return json.loads(path.read_text(encoding="utf-8"))

def local_rows(data):
    people={p["id"]:p["name"] for p in read(data/"people.json")}
    seats={p["id"]:p["name"] for p in read(data/"constituencies.json")}
    parties={p["id"]:p["label"] for p in read(data/"parties.json")}
    return [{"person_id":r["person_id"],"name":people[r["person_id"]],"house":r["house"],"state":r.get("state"),
        "constituency":seats.get(r.get("constituency_id")),"party":parties.get(r.get("party_id"))}
        for r in read(data/"membership-observations.json")]

def assess(current,historical,local,reviewed):
    denied={(r["namespace"],r["external_id"],r["person_id"]) for r in reviewed if r.get("review_status")=="rejected"}
    rows=candidates(current,local,denied)
    sources=Counter((r["namespace"],r["external_id"]) for r in rows)
    targets=Counter((r["namespace"],r["candidate_person_id"]) for r in rows)
    unique=[r for r in rows if sources[(r["namespace"],r["external_id"])]==targets[(r["namespace"],r["candidate_person_id"])]==1]
    current_ids={r["source_member_id"] for r in current if r["house"]=="LS"}
    historical_ids={r["source_member_id"] for r in historical}
    overlap=len(current_ids & historical_ids)
    return {"current_by_house":dict(Counter(r["house"] for r in current)),
        "official_emails_by_house":dict(Counter(r["house"] for r in current if r.get("official_email"))),
        "candidate_pairs":len(rows),"one_to_one_candidates":len(unique),
        "strong_one_to_one_candidates":sum(r["candidate_evidence"]["review_priority"]=="strong_candidate" for r in unique),
        "source_members_with_candidates":len(sources),"verified_links_created":0,
        "historical_probe":{"observations":len(historical),"overlap_with_current_ls_ids":overlap,"independently_verified":False,
        "suspected_ignored_term":bool(historical_ids) and overlap/len(historical_ids)>0.25}}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("current",type=Path);p.add_argument("historical",type=Path);p.add_argument("--data",type=Path,default=Path("data"))
    a=p.parse_args()
    print(json.dumps(assess(read(a.current),read(a.historical),local_rows(a.data),read(a.data/"reviewed-identity-registry.json")),sort_keys=True))
if __name__=="__main__": main()
