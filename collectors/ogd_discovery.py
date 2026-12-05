"""Search locally exported DataGovIndia metadata; never ingest unreviewed resources."""
import argparse,csv,json,re
from pathlib import Path
from collectors.source_runtime import private_path
TERMS=("parliament","lok sabha","rajya sabha","mplads","constituency","pincode","pin code","election","delimitation","local government directory")
def discover(rows):
    out={}
    for r in rows:
        rid=r.get("resource_id") or r.get("index_name") or ""
        title=r.get("title") or ""
        if not re.fullmatch(r"[0-9a-fA-F]{8}-(?:[0-9a-fA-F]{4}-){3}[0-9a-fA-F]{12}",rid):continue
        text=(title+" "+(r.get("description") or r.get("desc") or "")).casefold()
        matched=[t for t in TERMS if t in text]
        if matched:out[rid]={"resource_id":rid,"title":title,"matched_terms":matched,"catalog_url":"https://www.data.gov.in/resource/"+rid,"rights_status":"review","published":False}
    return sorted(out.values(),key=lambda r:(r["title"],r["resource_id"]))
def main():
    p=argparse.ArgumentParser();p.add_argument("metadata_csv",type=Path);p.add_argument("output",type=Path);a=p.parse_args()
    out=private_path(a.output)
    if out.exists():raise ValueError("output exists")
    with a.metadata_csv.open(encoding="utf-8-sig",newline="") as f:rows=discover(csv.DictReader(f))
    from collectors.common import write_json
    write_json(out,rows);print(json.dumps({"candidates":len(rows),"published":False}))
if __name__=="__main__":main()
