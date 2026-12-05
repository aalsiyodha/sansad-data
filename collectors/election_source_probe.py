"""Replayable pinned election source acquisition; aggregate QA only, not redistribution."""
import argparse
from collections import Counter
import csv
import gzip
import hashlib
import io
import json
from pathlib import Path
from collectors.source_runtime import run

ROOT=Path(__file__).resolve().parents[1]
def pins():
    return {r["id"]:r for r in json.loads((ROOT/"config/election-source-pins.json").read_text())["sources"]}

def inspect(raw,p):
    blob=hashlib.sha1(("blob "+str(len(raw))+"\0").encode()+raw).hexdigest()
    if blob!=p["blob"]:raise ValueError("pinned source blob mismatch")
    if p["gzip"]:
        with gzip.GzipFile(fileobj=io.BytesIO(raw)) as stream:
            data=stream.read(80_000_001)
    else:data=raw
    if len(data)>80_000_000:raise ValueError("uncompressed cap exceeded")
    reader=csv.DictReader(io.StringIO(data.decode("utf-8-sig"),newline=""),strict=True)
    fields=reader.fieldnames or []
    if len(set(fields))!=len(fields) or not {p["year"],p["name"]}<=set(fields):raise ValueError("unexpected election schema")
    counts=Counter();bad=0;pid_count=0;pid_col=next((f for f in fields if f.casefold()=="pid"),None)
    for row in reader:
        if None in row or any(v is None for v in row.values()):
            bad+=1;continue
        try:year=int(row[p["year"]])
        except (ValueError,TypeError):bad+=1;continue
        if not 1950<=year<=2100 or not row[p["name"]].strip():
            bad+=1;continue
        counts[year]+=1
        if pid_col and row[pid_col].strip().casefold() not in ("","na","nan","null"):pid_count+=1
    if not counts:raise ValueError("empty election source")
    return [{"source_id":p["id"],"source_url":p["url"],"source_blob_sha":blob,"sha256":hashlib.sha256(raw).hexdigest(),"source_rows":sum(counts.values()),"unparsed_rows":bad,"years":dict(sorted(counts.items())),"pid_column":pid_col,"rows_with_reported_pid":pid_count,"columns":fields,"published":False,"identity_links_created":0}]

def acquire(transport,source_id):
    p=pins()[source_id];raw,stamp=transport(p["url"])
    result=inspect(raw,p)
    result[0]["retrieved_on"]=stamp
    return result

def main():
    p=argparse.ArgumentParser();p.add_argument("source",choices=sorted(pins()));a=p.parse_args()
    rows=run(a.source,"pinned-election-audit",{"source_id":a.source},acquire)
    print(json.dumps(rows[0],sort_keys=True))
if __name__=="__main__":main()
