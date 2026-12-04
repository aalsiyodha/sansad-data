"""Publish source-attributed LS18 profile observations, not inferred person joins."""
import csv,json,pathlib,hashlib,re
from urllib.parse import urlparse
from collectors.common import write_json,write_csv
ROOT=pathlib.Path(__file__).resolve().parents[1]
def build(root=ROOT):
    source=root/"data/external/knowmoreindia/members_ls18.csv"
    raw=source.read_bytes()
    expected="9c8c7b30c3ef292ddb57e01d6f13e6a1bf627134"
    blob=hashlib.sha1(("blob "+str(len(raw))+"\0").encode()+raw).hexdigest()
    if blob!=expected:raise ValueError("LS18 member source pin changed")
    records=[];seen=set()
    with source.open(encoding="utf-8-sig",newline="") as f:
        for r in csv.DictReader(f):
            mid=r["member_no"].strip()
            if not mid.isdigit() or mid in seen:raise ValueError("Invalid source member identifier")
            seen.add(mid)
            photo=r["image_url"].strip()
            if photo and (urlparse(photo).scheme!="https" or urlparse(photo).hostname!="sansad.in"):photo=""
            terms=[int(t.strip()) for t in r["lok_sabhas"].split(",") if t.strip().isdigit()]
            records.append(dict(source_member_id=mid,namespace="knowmoreindia-ls-member-no",name=r["name"],house="LS",state=r["state"],constituency=r["constituency"],party=r["party"],party_short=r["party_short"],source_status=r["status"],gender_source_reported=r["gender"] or None,qualification=r["qualification"],profession=r["profession"],other_professions=r["other_professions"],reported_terms=terms,portrait_url=photo or None,portrait_rights="source URL only; reuse rights not established",source="https://github.com/knowmoreindia/parliament-questions-data",source_blob_sha=blob,person_id=None))
    write_json(root/"data/member-profiles.json",records)
    fields=["source_member_id","namespace","name","house","state","constituency","party","party_short","source_status","gender_source_reported","qualification","profession","other_professions","reported_terms","portrait_url","portrait_rights","source","source_blob_sha","person_id"]
    write_csv(root/"data/member-profiles.csv",[dict(r,reported_terms=";".join(map(str,r["reported_terms"]))) for r in records],fields)
    print("Profile observations",len(records),"portraits",sum(bool(r["portrait_url"]) for r in records))
if __name__=="__main__":build()
