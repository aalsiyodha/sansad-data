"""Export term observations; do not backfill earlier parties or seats from LS18."""
import json,pathlib
from collectors.common import write_json
ROOT=pathlib.Path(__file__).resolve().parents[1]
def main():
    profiles=json.loads((ROOT/"data/member-profiles.json").read_text())
    rows=[dict(namespace=p["namespace"],source_member_id=p["source_member_id"],person_id=None,house="LS",term=t,name=p["name"],party=None,constituency=None,source=p["source"],source_blob_sha=p["source_blob_sha"],status="source_reported_term") for p in profiles for t in sorted(set(p["reported_terms"]))]
    if not rows:raise ValueError("Empty history")
    write_json(ROOT/"data/historical-memberships.json",rows)
    print("Historical term observations",len(rows))
if __name__=="__main__":main()
