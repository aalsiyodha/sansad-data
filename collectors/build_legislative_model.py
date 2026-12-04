"""Non-destructive versioned projection; legacy consumers retain their paths and IDs."""
import json
from collectors.legislatures import ROOT,config
from collectors.common import write_json
def main():
    cfg=config();data=ROOT/"data"
    read=lambda n:json.loads((data/n).read_text())
    institutions={i["id"]:i for i in cfg["institutions"]}
    terms={institutions[t["institution_id"]]["house"]:t for t in cfg["terms"] if t["id"] in cfg["active_roster"]}
    memberships=[]
    for r in read("membership-observations.json"):
        t=terms[r["house"]]
        memberships.append(dict(r,institution_id=t["institution_id"],legislative_term_id=t["id"],boundary_edition_id=t["boundary_edition_id"],electoral_seat_version_id=None))
    profiles=read("member-profiles.json") if (data/"member-profiles.json").exists() else []
    gender=[dict(namespace=p["namespace"],source_member_id=p["source_member_id"],person_id=p.get("person_id"),value=p["gender_source_reported"],source=p["source"]) for p in profiles if p.get("gender_source_reported")]
    seats=[]
    for e in cfg["boundary_editions"]:
        path=data/"geography"/e["id"]/"pincode-index.json"
        if not path.exists():continue
        g=json.loads(path.read_text())
        for k,s in g["seats"].items():
            seats.append(dict(s,id=s["boundary_id"],institution_id=e["institution_id"],boundary_edition_id=e["id"],source_seat_key=k,reservation=None))
    obj=dict(schema_version="1.0",institutions=list(institutions.values()),terms=cfg["terms"],boundary_editions=cfg["boundary_editions"],memberships=memberships,seat_versions=seats,gender_observations=gender,reservation_observations=[],boundary_lineage=[],notes=["Legacy constituency labels are not verified seat version IDs.","Empty reservation and lineage arrays mean not collected, not unreserved or unchanged.","No cross-house or cross-source person inference."])
    write_json(data/"legislative-model.json",obj)
if __name__=="__main__":main()
