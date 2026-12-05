"""Build a deterministic, non-canonical profile view from existing snapshots.
Run from repository root: python -m collectors.build_profile_view
No provisional crosswalk is promoted to verified identity.
"""
import hashlib
import json
from pathlib import Path
from collections import defaultdict
from collectors.foundation_v1 import registry, project_profiles

def load(root, path):
    return json.loads((root / path).read_text(encoding="utf-8"))

def build(people, memberships, profiles, terms, crosswalk, reviewed=None):
    reviewed = reviewed or []
    _, accepted = registry(people, reviewed)
    persons = {}
    for p in people:
        pid = p["id"]
        if pid in persons:
            raise ValueError("duplicate person")
        persons[pid] = {"person_id":pid,"name":p["name"],"identity_status":"provisional",
                        "membership_observations":[],"candidate_source_profiles":[],
                        "source_provenance":p.get("provenance")}
    for m in memberships:
        if m["person_id"] not in persons:
            raise ValueError("orphan membership")
        persons[m["person_id"]]["membership_observations"].append(m)
    source_profiles = {}
    for p in profiles:
        key = (p["namespace"],p["source_member_id"])
        if not all(key) or key in source_profiles:
            raise ValueError("missing or duplicate source profile identifier")
        source_profiles[key] = {"namespace":key[0],"source_member_id":key[1],
                                "profile":p,"reported_terms":[],"candidate_person_ids":[]}
    for t in terms:
        key = (t["namespace"],t["source_member_id"])
        if key not in source_profiles:
            raise ValueError("orphan source term")
        source_profiles[key]["reported_terms"].append(t)
    candidates = defaultdict(set)
    reverse = defaultdict(set)
    for c in crosswalk:
        key = (c["namespace"],c["external_id"])
        pid = c["person_id"]
        if key not in source_profiles or pid not in persons:
            raise ValueError("orphan candidate crosswalk")
        if c.get("status") != "provisional_exact_multi_field":
            raise ValueError("unexpected candidate status")
        candidates[key].add(pid)
        reverse[pid].add(key)
    for key, ids in candidates.items():
        if key in accepted:
            continue
        source_profiles[key]["candidate_person_ids"] = sorted(ids)
        if len(ids) == 1:
            pid = next(iter(ids))
            if len(reverse[pid]) == 1:
                persons[pid]["candidate_source_profiles"].append(
                    {"namespace":key[0],"source_member_id":key[1],
                     "status":"provisional_exact_multi_field"})
    resolved, unresolved = project_profiles(people, reviewed, {"source_profiles":profiles,"historical_memberships":terms})
    for p in resolved:
        target=persons[p["person_id"]]
        target["identity_status"]=p["identity_status"]
        target["verified_external_ids"]=p["external_ids"]
        target["verified_records"]=p["records"]
    return {"profiles":[persons[k] for k in sorted(persons)],
            "source_profiles":[source_profiles[k] for k in sorted(source_profiles)],
            "quality":{"person_records":len(persons),"source_profiles":len(source_profiles),
                       "historical_term_observations":len(terms),
                       "unambiguous_candidate_links":sum(len(p["candidate_source_profiles"]) for p in persons.values()),
                       "verified_links":len(accepted),"complete_historical_roster":False}}

def main():
    root = Path(".")
    paths = ["data/people.json","data/membership-observations.json","data/member-profiles.json",
             "data/historical-memberships.json","data/interop/person-crosswalk.json","data/reviewed-identity-registry.json"]
    result = build(*(load(root,p) for p in paths))
    result["input_sha256"] = {p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in paths}
    output = root/"data/experimental/profile-view.json"
    output.parent.mkdir(parents=True,exist_ok=True)
    temporary = output.with_suffix(".tmp")
    temporary.write_text(json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(",",":"))+"\n",encoding="utf-8")
    temporary.replace(output)
    print(json.dumps(result["quality"],sort_keys=True))

if __name__ == "__main__":
    main()
