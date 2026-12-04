"""Download source-linked portraits and create small WebP files; no inferred identity."""
import csv,hashlib,io,json,pathlib,urllib.parse,urllib.request,zipfile,concurrent.futures
from PIL import Image,ImageOps
ROOT=pathlib.Path(__file__).resolve().parents[1]
MAX=20000
def compress(raw):
    with Image.open(io.BytesIO(raw)) as img:
        img.load()
        img=ImageOps.exif_transpose(img).convert("RGB")
        if min(img.size)<24:raise ValueError("Image too small")
        for size in (320,256,192,160,128,96):
            im=img.copy();im.thumbnail((size,size),Image.Resampling.LANCZOS)
            for q in (82,72,62,52,42,32):
                out=io.BytesIO();im.save(out,format="WEBP",quality=q,method=4)
                if len(out.getvalue())<=MAX:return out.getvalue(),im.size
    raise ValueError("Compression target not met")
def download(row,out):
    mid=row["member_no"];url=row["image_url"]
    try:
        if not mid.isdigit() or urllib.parse.urlparse(url).scheme!="https" or urllib.parse.urlparse(url).hostname!="sansad.in":raise ValueError("Unapproved source")
        req=urllib.request.Request(url,headers={"User-Agent":"SansadData/0.6 portrait archive (github.com/aalsiyodha/sansad-data)"})
        with urllib.request.urlopen(req,timeout=25) as resp:
            if urllib.parse.urlparse(resp.geturl()).hostname!="sansad.in":raise ValueError("Unexpected redirect")
            raw=resp.read(5_000_001)
        if len(raw)>5_000_000:raise ValueError("Source exceeds size cap")
        data,size=compress(raw);path="images/ls-"+mid+".webp";(out/path).write_bytes(data)
        return dict(source_member_id=mid,namespace="knowmoreindia-ls-member-no",name=row["name"],source_status=row["status"],source_url=url,path=path,bytes=len(data),width=size[0],height=size[1],sha256=hashlib.sha256(data).hexdigest(),original_sha256=hashlib.sha256(raw).hexdigest(),rights="Source rights apply; no open license asserted"),None
    except Exception as e:return None,dict(source_member_id=mid,source_url=url,error=type(e).__name__,detail=str(e)[:200])
def main():
    out=ROOT/"official-portrait-release";(out/"images").mkdir(parents=True,exist_ok=True)
    with (ROOT/"data/external/knowmoreindia/members_ls18.csv").open(encoding="utf-8-sig") as f:rows=list(csv.DictReader(f))
    records=[];failures=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        for record,error in pool.map(lambda r:download(r,out),rows):
            if record:records.append(record)
            else:failures.append(error)
    manifest=dict(scope="LS18 source profile observations including former members; no independent current membership assertion",attempted=len(rows),downloaded=len(records),failed=len(failures),target_max_bytes=MAX,total_image_bytes=sum(r["bytes"] for r in records),records=records,failures=failures)
    (out/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n")
    with zipfile.ZipFile(out/"portraits.zip","w",zipfile.ZIP_DEFLATED) as z:
        z.write(out/"manifest.json","manifest.json")
        for r in records:z.write(out/r["path"],r["path"])
    print({k:v for k,v in manifest.items() if k not in ("records","failures")})
    if not records:raise ValueError("No official portraits downloaded")
if __name__=="__main__":main()
