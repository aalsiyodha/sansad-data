"""Shared transport and deterministic file utilities."""
import csv, io, json, os, pathlib, re, tempfile, time, unicodedata
import urllib.request, urllib.error
def canonical(value):
    return " ".join(unicodedata.normalize("NFKC",value).casefold().split())
def match_key(value):
    return " ".join(re.findall(r"\w+",canonical(value).replace("&"," and ")))
def state(value):
    return {"nct of delhi":"Delhi","national capital territory of delhi":"Delhi","jammu and kashmir":"Jammu and Kashmir","jammu kashmir":"Jammu and Kashmir","orissa":"Odisha","keralam":"Kerala"}.get(match_key(value),value.strip())
def atomic_text(path,text):
    path=pathlib.Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(prefix=".stage-",dir=path.parent)
    try:
        with os.fdopen(fd,"w",encoding="utf-8",newline="") as f:
            f.write(text)
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)
def write_json(path,obj):
    atomic_text(path,json.dumps(obj,ensure_ascii=False,indent=2,sort_keys=True)+"\n")
def write_csv(path,rows,fields):
    buf=io.StringIO(newline="")
    w=csv.DictWriter(buf,fieldnames=fields,extrasaction="ignore")
    w.writeheader(); w.writerows(rows)
    atomic_text(path,buf.getvalue())
def fetch(url,limit=8_000_000,timeout=45,headers=None):
    req=urllib.request.Request(url,headers={"User-Agent":"SansadData/0.5 (weekly public data; github.com/aalsiyodha/sansad-data)","Accept":"application/json, text/csv, */*",**(headers or {})})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req,timeout=timeout) as res:
                raw=res.read(limit+1)
            if len(raw)>limit: raise ValueError("Response exceeds size limit")
            return raw
        except urllib.error.HTTPError as exc:
            if exc.code not in (429,500,502,503,504) or attempt==2: raise
            delay=exc.headers.get("Retry-After") if exc.headers else None
            if delay and delay.isdigit() and int(delay)>60: raise
            time.sleep(max(2*3**attempt,int(delay) if delay and delay.isdigit() else 0))
        except (urllib.error.URLError,TimeoutError,ConnectionError):
            if attempt==2: raise
            time.sleep(2*3**attempt)
def factual_rows(rows):
    return sorted((json.dumps({k:v for k,v in r.items() if k!="retrieved_url"},sort_keys=True,ensure_ascii=False) for r in rows))
def coverage(rows):
    counts={h:sum(r["house"]==h for r in rows) for h in ("LS","RS")}
    if not 480<=counts["LS"]<=543 or not 210<=counts["RS"]<=245:
        raise ValueError("Unexpected house coverage "+str(counts))
    return counts
