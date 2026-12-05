"""Private replayable secondary-source diagnostics; never publish entity rows."""
import argparse,csv,io,json,hashlib
from collections import Counter
from urllib.parse import urlencode
from collectors.source_runtime import run
BIO_COMMIT="9f3cac194f65cd1727f75d13a2f8f7aca1830279"
BIO_PINS={"loksabha_2014.csv":"c89dd3ccc92bca89e6135d33dacba3a2b9461595","loksabha_2015.csv":"aad7a1acd72df3c554639f318ed86426f50a1915","rajyasabha_2014.csv":"62077f56bed00ac26fcb5df2ca5f2ae60e4aa0e4","rajyasabha_2015.csv":"a7e49b1f5ef652b3f92411ff581c5d7edb6c68e3"}
def inspect_bio(raw,filename):
    if hashlib.sha1(("blob "+str(len(raw))+"\0").encode()+raw).hexdigest()!=BIO_PINS[filename]:raise ValueError("biography pin mismatch")
    reader=csv.DictReader(io.StringIO(raw.decode("utf-8-sig"),newline=""),strict=True)
    if not reader.fieldnames or "mpcode" not in reader.fieldnames:raise ValueError("unexpected biography schema")
    ids=set()
    for row in reader:
        if None in row or any(v is None for v in row.values()):raise ValueError("malformed biography row")
        key=row["mpcode"].strip()
        if not key or key in ids:raise ValueError("duplicate or missing biography key")
        ids.add(key)
    if not ids:raise ValueError("empty biography source")
    return {"file":filename,"records":len(ids),"sha256":hashlib.sha256(raw).hexdigest(),"source_commit":BIO_COMMIT}
def inspect_sanctions(raw):
    counts=Counter();ids=set()
    for line in raw.splitlines():
        if not line.strip():continue
        r=json.loads(line)
        if not isinstance(r,dict) or not r.get("id") or not r.get("schema"):raise ValueError("invalid FtM entity")
        if r["id"] in ids:raise ValueError("duplicate entity ID")
        ids.add(r["id"]);counts[r["schema"]]+=1
    if not counts.get("Person"):raise ValueError("no persons")
    return {"entity_counts":dict(counts),"sha256":hashlib.sha256(raw).hexdigest(),"identity_links_created":0}
def inspect_ogd(raw):
    r=json.loads(raw)
    if not isinstance(r,dict) or not isinstance(r.get("records"),list):raise ValueError("OGD list unavailable")
    return {"catalog_total":r.get("total"),"sample_records":len(r["records"]),"sha256":hashlib.sha256(raw).hexdigest()}
def acquire(transport,source_id):
    if source_id=="indian-politician-bios":
        out=[]
        for filename in BIO_PINS:
            url="https://raw.githubusercontent.com/in-rolls/indian_politician_bios/"+BIO_COMMIT+"/data/"+filename
            raw,stamp=transport(url)
            out.append(dict(inspect_bio(raw,filename),source_url=url,retrieved_on=stamp,published=False))
        return out
    if source_id=="opensanctions":
        url="https://data.opensanctions.org/datasets/latest/in_sansad/entities.ftm.json"
        raw,stamp=transport(url)
        return [dict(inspect_sanctions(raw),source_url=url,retrieved_on=stamp,published=False)]
    if source_id=="ogd-india":
        url="https://api.data.gov.in/lists?"+urlencode({"format":"json","notfilters[source]":"visualize.data.gov.in","filters[active]":1,"offset":0,"limit":10})
        raw,stamp=transport(url)
        return [dict(inspect_ogd(raw),source_url=url,retrieved_on=stamp,published=False)]
    raise ValueError("unknown source")
def main():
    p=argparse.ArgumentParser();p.add_argument("source",choices=["indian-politician-bios","opensanctions","ogd-india"]);a=p.parse_args()
    print(json.dumps(run(a.source,"secondary-source-audit",{"source_id":a.source},acquire),sort_keys=True))
if __name__=="__main__":main()
