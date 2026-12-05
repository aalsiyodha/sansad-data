"""Historical Rajya Sabha source adapter. No private contact or family fields.
Input is the original TCPD CSV obtained under applicable source terms.
Output is source-scoped observations, not verified cross-house identities.
"""
import argparse
import csv
import hashlib
import json
from datetime import datetime
from pathlib import Path

SOURCE = "https://github.com/tcpd/rs-data-release"
BLOB = "151166a55fcc5a70da278a74f015c6b152f57cce"

def clean(v):
    v=(v or "").strip()
    return None if v.lower() in ("","na","n/a","nan","null","-") else v

def parse_date(v):
    v=clean(v)
    if v is None:
        return None
    for fmt in ("%d-%m-%Y","%Y-%m-%d","%d/%m/%Y"):
        try:
            return datetime.strptime(v,fmt).date().isoformat()
        except ValueError:
            pass
    return None

def build(rows):
    records=[]
    seen=set()
    for row in rows:
        sid=clean(row["ID"])
        name=clean(row["Member_Name"])
        if not sid or not name:
            raise ValueError("missing source identity")
        term=clean(row["Term_No"])
        start=parse_date(row["Start_Date"])
        actual=parse_date(row["End_Date_Actual"])
        scheduled=parse_date(row["End_Date_Term"])
        warnings=[]
        for field, parsed in (("Start_Date",start),("End_Date_Actual",actual),("End_Date_Term",scheduled)):
            if clean(row[field]) and parsed is None:
                warnings.append("unparsed_"+field)
        if start and actual and actual<start:
            warnings.append("reversed_actual_interval")
        key=(sid,term,start,clean(row["Start_Date"]),clean(row["State"]))
        if key in seen:
            warnings.append("duplicate_source_key")
        seen.add(key)
        records.append({"house":"RS","namespace":"tcpd-rsd-v1.30","source_member_id":sid,
            "person_id":None,"name":name,"source_term_number":term,
            "start_date":start,"actual_end_date":actual,"scheduled_end_date":scheduled,
            "date_raw":{k:clean(row[k]) for k in ("Start_Date","End_Date_Actual","End_Date_Term")},
            "party":clean(row["Party"]),"state":clean(row["State"]),
            "nominated_raw":clean(row["Nominated"]),"source_status_as_of_2022_07_20":clean(row["Type"]),
            "reason_for_vacation":clean(row["Reason_of_Vacation"]),
            "source_url":SOURCE,"source_release":"1.30","warnings":warnings})
    if not records:
        raise ValueError("empty historical import")
    return records

def main():
    p=argparse.ArgumentParser()
    p.add_argument("input",type=Path)
    p.add_argument("output",type=Path)
    args=p.parse_args()
    raw=args.input.read_bytes()
    git_hash=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\x00"+raw).hexdigest()
    if git_hash!=BLOB:
        raise ValueError("unexpected upstream blob; review before updating")
    with args.input.open(encoding="utf-8-sig",newline="") as f:
        records=build(csv.DictReader(f))
    report={"source":SOURCE,"source_blob_sha":git_hash,"input_sha256":hashlib.sha256(raw).hexdigest(),
            "coverage_end":"2022-07-20","complete_roster_independently_verified":False,
            "observations":len(records),"source_person_ids":len({r["source_member_id"] for r in records}),
            "warning_records":sum(bool(r["warnings"]) for r in records),"records":records}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    tmp=args.output.with_suffix(".tmp")
    tmp.write_text(json.dumps(report,ensure_ascii=False,sort_keys=True)+"\n",encoding="utf-8")
    tmp.replace(args.output)

if __name__=="__main__":
    main()
