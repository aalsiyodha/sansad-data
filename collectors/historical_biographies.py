"""Pinned RS and archived LS/RS biography adapters. Private staging, no inferred identity."""
import argparse,csv,hashlib,io,json,re
from pathlib import Path
from collections import Counter
from datetime import datetime
from collectors.common import write_json
from collectors.source_runtime import private_path
from collectors.import_tcpd_rs import BLOB,SOURCE,verify_blob,clean
from collectors.enrichment_source_probe import BIO_PINS,BIO_COMMIT,inspect_bio
ROOT=Path(__file__).resolve().parents[1]
def dob(value):
    value=clean(value)
    if not value:return None
    for fmt in ("%Y-%m-%d","%d-%m-%Y","%d/%m/%Y","%d %B %Y","%d %b %Y"):
        try:
            d=datetime.strptime(value,fmt).date()
            if 1800<=d.year<=2022:return d.isoformat()
        except ValueError:pass
    return None
def groups_for(raw,groups):
    labels=[v.strip() for v in re.split(r"[,;]",raw or "") if v.strip()]
    tokens={" ".join(v.casefold().split()) for v in labels}
    return sorted(g for g,aliases in groups.items() if tokens.intersection(" ".join(v.casefold().split()) for v in aliases))
def project_rs(rows,groups):
    out=[];seen=set()
    for i,r in enumerate(rows,1):
        sid=clean(r["ID"])
        if not sid or not clean(r["Member_Name"]):raise ValueError("missing source member")
        key=(sid,clean(r["Term_No"]),clean(r["Start_Date"]))
        if key in seen:raise ValueError("duplicate term observation")
        seen.add(key)
        raw=clean(r["Profession"])
        year=clean(r.get("Year_of_Birth"))
        d=dob(r["Date_of_Birth"])
        # Do not synthesize birth day or month from a year.
        out.append(dict(namespace="tcpd-rsd-v1.30",source_member_id=sid,person_id=None,name=r["Member_Name"],house="RS",birth_date=d,birth_year=d[:4] if d else year if year and re.fullmatch(r"[0-9]{4}",year) else None,birth_date_raw=clean(r["Date_of_Birth"]),profession_raw=raw,occupation_groups=groups_for(raw,groups),qualification=clean(r["Educational_Qualification"]),books_published_source_reported=clean(r["Books_Published"]),freedom_fighter_source_reported=clean(r["Freedom_Fighter"]),term_number=clean(r["Term_No"]),reported_total_terms=clean(r["Total_Terms"]),start_date_raw=clean(r["Start_Date"]),status_as_of_2022_07_20=clean(r["Type"]),prior_mla_service=None,source_url=SOURCE,source_blob_sha=BLOB,source_record_id=BLOB+":"+str(i)))
    return out
def project_archive(raw,filename,groups):
    inspect_bio(raw,filename)
    rows=csv.DictReader(io.StringIO(raw.decode("utf-8-sig"),newline=""))
    out=[]
    for r in rows:
        name=clean(r.get("Name"))
        if not name:continue
        profession=clean(r.get("Profession"))
        out.append(dict(namespace="in-rolls-archived-"+filename.split("_")[0],source_member_id=r["mpcode"].strip(),person_id=None,name=name,house="LS" if filename.startswith("loksabha") else "RS",snapshot=filename,birth_date=dob(r.get("Date of Birth")),birth_date_raw=clean(r.get("Date of Birth")),profession_raw=profession,occupation_groups=groups_for(profession,groups),qualification=clean(r.get("Educational Qualifications")),prior_mla_service=None,source_blob_sha=BIO_PINS[filename],source_url="https://github.com/in-rolls/indian_politician_bios/blob/"+BIO_COMMIT+"/data/"+filename))
    return out
def main():
    p=argparse.ArgumentParser();p.add_argument("input",type=Path);p.add_argument("output",type=Path);p.add_argument("--archive",choices=BIO_PINS);a=p.parse_args()
    target=private_path(a.output)
    if target.exists():raise ValueError("output exists")
    raw=a.input.read_bytes()
    groups=json.loads((ROOT/"config/occupation-groups.json").read_text())["groups"]
    if a.archive:rows=project_archive(raw,a.archive,groups)
    else:
        verify_blob(raw)
        rows=project_rs(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"),newline="")),groups)
    if not rows:raise ValueError("empty source")
    write_json(target,rows)
    print(json.dumps(dict(observations=len(rows),distinct_source_ids=len({r["source_member_id"] for r in rows}),birth_dates=sum(bool(r["birth_date"]) for r in rows),occupation_groups=dict(Counter(g for r in rows for g in r["occupation_groups"])),published=False,verified_links=0),sort_keys=True))
if __name__=="__main__":main()
