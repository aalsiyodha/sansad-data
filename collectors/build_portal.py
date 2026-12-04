"""Generate a static catalogue and safe, small previews from the checkout."""
import csv,json,hashlib,pathlib,re,datetime
from itertools import islice
try:
    from .common import write_json,atomic_text
except ImportError:
    from common import write_json,atomic_text
ROOT=pathlib.Path(__file__).resolve().parents[1]
def date_value(value):
    for fmt in ("%Y-%m-%d","%d/%m/%Y","%d-%m-%Y","%d %b %Y","%d %B %Y"):
        try: return datetime.datetime.strptime(value.strip(),fmt).date().isoformat()
        except ValueError: pass
    return None
def build(root=ROOT):
    data=root/"data"; site=root/"site"
    catalog=json.loads((data/"catalog.json").read_text())
    manifest=json.loads((data/"external/knowmoreindia/questions/manifest.json").read_text())
    members=json.loads((data/"members.json").read_text())
    quality=json.loads((data/"quality.json").read_text()) if (data/"quality.json").exists() else {}
    status=json.loads((data/"status.json").read_text()) if (data/"status.json").exists() else {}
    rows=[{k:r.get(k,"") for k in ("name","house","state","constituency","party")} for r in members["members"]]
    write_json(site/"members.json",rows)
    coverage=[]
    for entry in manifest["files"]:
        p=data/"external/knowmoreindia/questions"/entry["file"]
        if not p.is_file():
            coverage.append(dict(file=entry["file"],status="not in checkout",records=entry["rows"]))
            continue
        h=hashlib.sha256()
        with p.open("rb") as f:
            for b in iter(lambda:f.read(1048576),b""):h.update(b)
        if h.hexdigest()!=entry["sha256"]: raise ValueError("Question checksum mismatch: "+p.name)
        sample=[]; dates=[]; invalid=0; count=0
        with p.open(encoding="utf-8-sig",newline="") as f:
            for r in csv.DictReader(f):
                count+=1
                d=date_value(r["date"])
                if d: dates.append(d)
                else: invalid+=1
                if len(sample)<100: sample.append({k:r.get(k,"") for k in ("lok_sabha","session","type","question_no","date","ministry","subject","pdf_url","pdf_url_hindi")})
        if count!=entry["rows"]: raise ValueError("Question count mismatch")
        write_json(site/"samples"/p.with_suffix(".json").name,dict(source_sha256=entry["sha256"],sample=sample))
        coverage.append(dict(file=p.name,records=count,first=min(dates) if dates else None,last=max(dates) if dates else None,unparsed_dates=invalid,preview="samples/"+p.with_suffix(".json").name,status="checksum verified"))
    info=dict(catalog=catalog,coverage=coverage,roster_import=members["updated"],source=members["source"],quality=quality,status=status,question_records=manifest["total_rows"])
    write_json(site/"catalog.json",info)
    out=["# Datasets","","Use main for discovery; pin the publication commit for reproducibility.","","| Dataset | Records | Format | Availability | Download |","|---|---:|---|---|---|"]
    for e in catalog["datasets"]:
        link="[Download](https://raw.githubusercontent.com/aalsiyodha/sansad-data/main/"+e["path"]+")" if e["status"]=="published_snapshot" else "—"
        out.append(f'| {e["id"]} | {e["records"] if e["records"] is not None else "—"} | {e["format"]} | {e["status"]} | {link} |')
    out+=["","## Question coverage","","| Term file | Rows | Earliest | Latest | Unparsed dates |","|---|---:|---|---|---:|"]
    for c in coverage:out.append(f'| {c["file"]} | {c["records"]} | {c.get("first") or "unknown"} | {c.get("last") or "unknown"} | {c.get("unparsed_dates","—")} |')
    out+=["","See [bulk releases](https://github.com/aalsiyodha/sansad-data/releases), [dictionary](docs/data-dictionary.md) and [quality](docs/status.md)."]
    atomic_text(root/"DATASETS.md","\n".join(out)+"\n")
if __name__=="__main__": build()
