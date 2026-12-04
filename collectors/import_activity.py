"""Keep ODbL source datasets independent of the canonical roster."""
import csv,io,json,pathlib,hashlib,urllib.parse
from collectors.common import fetch,atomic_text,write_json
ROOT=pathlib.Path(__file__).resolve().parents[1]
SOURCES=[("Vonter/india-representatives-activity","csv/Lok Sabha.csv","activity-ls.csv","PRS India"),("Vonter/india-representatives-activity","activity/Debates/Lok Sabha/18th.csv","debates-ls18.csv","PRS India"),("Vonter/india-mplads-works","csv/MPLADS.csv","mplads.csv","MPLADS portal")]
def main():
    target=ROOT/"data/external/odbl/manifest.json"
    previous=json.loads(target.read_text()) if target.exists() else []
    manifest={r["file"]:r for r in previous}
    successes=0
    for repo,path,out,credit in SOURCES:
        try:
            branch=json.loads(fetch("https://api.github.com/repos/"+repo))["default_branch"]
            sha=json.loads(fetch("https://api.github.com/repos/"+repo+"/commits/"+urllib.parse.quote(branch,safe="")))["sha"]
            url="https://raw.githubusercontent.com/"+repo+"/"+sha+"/"+urllib.parse.quote(path)
            raw=fetch(url,limit=90_000_000,timeout=120)
            content=raw.decode("utf-8-sig")
            reader=csv.reader(io.StringIO(content));header=next(reader)
            if len(header)<3:raise ValueError("Unexpected CSV")
            # Do not republish direct personal contact columns.
            if any(any(w in h.casefold() for w in ("email","mobile","phone","address","telephone")) for h in header):raise ValueError("Contact field requires review")
            count=0
            for row in reader:
                if len(row)!=len(header):raise ValueError("Malformed CSV")
                count+=1
            if not count:raise ValueError("Empty CSV")
            atomic_text(ROOT/"data/external/odbl"/out,content)
            manifest[out]=dict(file=out,repo=repo,commit=sha,source_url=url,credit=credit,license="ODbL-1.0",records=count,sha256=hashlib.sha256(content.encode()).hexdigest())
            successes+=1
            print(out,count)
        except Exception as e:print(out,"unavailable",type(e).__name__)
    if not successes:raise ValueError("No successful source imports")
    write_json(target,[manifest[k] for k in sorted(manifest)])
if __name__=="__main__":main()
