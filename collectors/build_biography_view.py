"""Source-scoped biographical observations from the pinned, already published KMI CSV."""
import csv,hashlib,json,re
from datetime import date
from pathlib import Path
from collections import Counter
from collectors.common import write_json,write_csv
from collectors.foundation_v1 import registry
from collectors.membership_status import classify
ROOT=Path(__file__).resolve().parents[1]
SOURCE="https://github.com/knowmoreindia/parliament-questions-data"
BLOB="9c8c7b30c3ef292ddb57e01d6f13e6a1bf627134"
NS="knowmoreindia-ls-member-no"
def clean(value):
    v=(value or "").strip()
    return None if v.casefold() in ("","na","n/a","null","nan","-") else v
def token(value):
    return " ".join(value.casefold().split())
def birth(value):
    v=clean(value)
    if not v or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}",v):return None
    try:
        d=date.fromisoformat(v)
        return d.isoformat() if date(1850,1,1)<=d<=date(2024,6,4) else None
    except ValueError:return None
def age_on(value,as_of):
    if not value:return None
    d=date.fromisoformat(value)
    if d>as_of:return None
    return as_of.year-d.year-((as_of.month,as_of.day)<(d.month,d.day))
def build(rows,people,reviewed,groups):
    _,accepted=registry(people,reviewed)
    mapping={}
    for group,labels in groups.items():
        for label in labels:mapping.setdefault(token(label),set()).add(group)
    out=[];seen=set()
    for r in rows:
        mid=r["member_no"].strip()
        if not mid.isdigit() or mid in seen:raise ValueError("duplicate or invalid biography ID")
        seen.add(mid)
        # Keep original labels; use only explicit, reviewed vocabulary aliases.
        primary=clean(r["profession"])
        other=clean(r["other_professions"])
        labels=list(dict.fromkeys(v for v in ([primary]+[clean(x) for x in (other or "").split(",")]) if v))
        occupations=sorted({g for v in labels for g in mapping.get(token(v),set())})
        terms=sorted({int(t.strip()) for t in r["lok_sabhas"].split(",") if t.strip().isdigit() and 1<=int(t.strip())<=18})
        dob=birth(r["date_of_birth"])
        reported_count=clean(r["terms"])
        reported_count=int(reported_count) if reported_count and reported_count.isdigit() else None
        out.append(dict(namespace=NS,source_member_id=mid,person_id=accepted.get((NS,mid)),name=r["name"],house="LS",source_status=r["status"],membership_status=classify(r["status"]),membership_scope="LS18 source snapshot; not live verification",birth_date=dob,birth_date_raw=clean(r["date_of_birth"]),age_on_2024_06_04=age_on(dob,date(2024,6,4)),gender_source_reported=clean(r["gender"]),qualification=clean(r["qualification"]),profession_primary=primary,other_professions_raw=other,occupation_labels=labels,occupation_groups=occupations,unmapped_occupation_labels=[v for v in labels if token(v) not in mapping],reported_ls_terms=terms,distinct_reported_ls_terms=len(terms) if terms else None,source_reported_term_count=reported_count,prior_ls_service=(any(t<18 for t in terms) if terms else None),multiple_reported_ls_terms=(len(terms)>1 if terms else None),prior_mla_service=None,vital_status="deceased_source_reported" if token(r["status"])=="died" else "unknown",source_url=SOURCE,source_blob_sha=BLOB))
    if not out:raise ValueError("empty biography input")
    return sorted(out,key=lambda r:int(r["source_member_id"]))
def main():
    d=ROOT/"data"
    source=d/"external/knowmoreindia/members_ls18.csv"
    raw=source.read_bytes()
    if hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()!=BLOB:raise ValueError("source pin changed")
    load=lambda name:json.loads((d/name).read_text())
    groups=json.loads((ROOT/"config/occupation-groups.json").read_text())["groups"]
    with source.open(encoding="utf-8-sig",newline="") as f:rows=build(csv.DictReader(f),load("people.json"),load("reviewed-identity-registry.json"),groups)
    write_json(d/"biography-observations.json",rows)
    fields=list(rows[0])
    write_csv(d/"biography-observations.csv",[{k:json.dumps(v,ensure_ascii=False,separators=(",",":")) if isinstance(v,list) else v for k,v in r.items()} for r in rows],fields)
    quality=dict(records=len(rows),birth_dates=sum(r["birth_date"] is not None for r in rows),multiple_reported_ls_terms=sum(r["multiple_reported_ls_terms"] is True for r in rows),occupation_groups=dict(sorted(Counter(g for r in rows for g in r["occupation_groups"]).items())),source_status=dict(Counter(r["source_status"] for r in rows)),prior_mla_service_known=0,reviewed_links=sum(bool(r["person_id"]) for r in rows),age_reference_date="2024-06-04",scope="LS18 source profiles only")
    write_json(d/"biography-quality.json",quality)
    print(json.dumps(quality,sort_keys=True))
if __name__=="__main__":main()
