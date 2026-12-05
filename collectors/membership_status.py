"""Scope membership status to a source, house and observation; never infer death or retirement."""
import json
from pathlib import Path
from collectors.common import write_json
ROOT=Path(__file__).resolve().parents[1]
def classify(value):
    token=str(value or "").strip().casefold()
    if token in ("sitting","current","reported_current_unverified"):return "source_reported_sitting"
    if token in ("former","ex-mp","ex mp","former member","ex","ex-member","died","resigned"):return "source_reported_former"
    if token=="source_reported_term":return "historical_term_observation"
    return "unknown"
def project(profiles,terms):
    result=[]
    for p in profiles:
        result.append(dict(namespace=p["namespace"],source_member_id=p["source_member_id"],house=p["house"],term=18 if p["namespace"]=="knowmoreindia-ls-member-no" else None,status=classify(p.get("source_status")),source_status=p.get("source_status"),source_url=p["source"],observed_on=p.get("retrieved_on"),person_id=None))
    for p in terms:
        result.append(dict(namespace=p["namespace"],source_member_id=p["source_member_id"],house=p["house"],term=p["term"],status="historical_term_observation",source_status=p["status"],source_url=p["source"],observed_on=None,person_id=None))
    return sorted(result,key=lambda r:(r["namespace"],r["source_member_id"],r["term"] or 0,r["status"]))
def main():
    d=ROOT/"data"
    load=lambda n:json.loads((d/n).read_text())
    write_json(d/"membership-status.json",project(load("member-profiles.json"),load("historical-memberships.json")))
if __name__=="__main__":main()
