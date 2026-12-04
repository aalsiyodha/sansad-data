"""Download one catalogued file at an immutable revision, checking its digest."""
import argparse,hashlib,json,pathlib,re,urllib.request
REPO="aalsiyodha/sansad-data"
def fetch(url,limit):
    req=urllib.request.Request(url,headers={"User-Agent":"SansadData-example/0.5.1"})
    with urllib.request.urlopen(req,timeout=60) as r: raw=r.read(limit+1)
    if len(raw)>limit: raise ValueError("Download limit exceeded")
    return raw
def main():
    p=argparse.ArgumentParser()
    p.add_argument("dataset",nargs="?",default="members")
    p.add_argument("--commit")
    p.add_argument("--output",type=pathlib.Path,required=True)
    p.add_argument("--max-bytes",type=int,default=5_000_000)
    a=p.parse_args()
    sha=a.commit or json.loads(fetch("https://api.github.com/repos/"+REPO+"/commits/main",1_000_000))["sha"]
    if not re.fullmatch("[0-9a-f]{40}",sha): raise ValueError("Full commit SHA required")
    base="https://raw.githubusercontent.com/"+REPO+"/"+sha+"/"
    catalog=json.loads(fetch(base+"data/catalog.json",2_000_000))
    e=next(x for x in catalog["datasets"] if x["id"]==a.dataset)
    path=e["path"]
    if not path.startswith("data/") or not re.fullmatch(r"[a-zA-Z0-9_./-]+",path) or ".." in path.split("/"): raise ValueError("Unsafe path")
    if e["status"]!="published_snapshot" or not e.get("sha256"): raise ValueError("Dataset unavailable")
    if e["bytes"]>a.max_bytes: raise ValueError("Increase explicit size limit or choose a smaller file")
    raw=fetch(base+path,a.max_bytes)
    if len(raw)!=e["bytes"] or hashlib.sha256(raw).hexdigest()!=e["sha256"]: raise ValueError("Checksum/size mismatch")
    with a.output.open("xb") as f: f.write(raw)
    print(sha,path,len(raw))
if __name__=="__main__":main()
