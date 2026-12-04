"""Archive independently licensed Commons portraits with name + exact birth-date evidence.
Official portrait URLs are retained in profiles; no unlicensed mirroring.
"""
import csv,datetime,hashlib,html,json,pathlib,re,time,unicodedata,urllib.parse,urllib.request,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[1]
UA="SansadDataPortraits/0.1 (https://github.com/aalsiyodha/sansad-data; public research archive)"
def request(url,limit=10_000_000):
    req=urllib.request.Request(url,headers={"User-Agent":UA,"Accept":"*/*"})
    with urllib.request.urlopen(req,timeout=60) as res:
        data=res.read(limit+1)
        if len(data)>limit:raise ValueError("Response limit")
        return data
def norm(s):
    return " ".join(sorted(re.findall(r"\w+",unicodedata.normalize("NFKC",s).casefold())))
def identity(name,dob):return norm(name),dob[:10]
def json_url(base,params):
    return json.loads(request(base+"?"+urllib.parse.urlencode(params)))
def candidates():
    q='''SELECT DISTINCT ?person ?name ?birth ?image WHERE {
      VALUES ?position { wd:Q16556694 wd:Q17324844 }
      ?person wdt:P39 ?position; wdt:P569 ?birth; wdt:P18 ?image; rdfs:label ?name.
      FILTER(LANG(?name)="en")
    }'''
    return json_url("https://query.wikidata.org/sparql",{"query":q,"format":"json"})["results"]["bindings"]
def plain(v):return html.unescape(re.sub("<[^>]+>","",v)).strip()
def image_info(filename):
    data=json_url("https://commons.wikimedia.org/w/api.php",dict(action="query",format="json",formatversion=2,titles="File:"+filename,prop="imageinfo",iiprop="url|extmetadata|mime|size",iiurlwidth=320))
    pages=data["query"]["pages"]
    return pages[0]["imageinfo"][0]
def approved(info):
    meta=info.get("extmetadata",{})
    get=lambda k:plain(meta.get(k,{}).get("value",""))
    license=get("LicenseShortName")
    if not re.fullmatch(r"CC (?:BY(?:-SA)? (?:2\.0|2\.5|3\.0|4\.0)|0(?: 1\.0)?)|Public domain",license,re.I):return None
    source=get("Credit")+" "+get("ImageDescription")+" "+get("Artist")
    # Parliament's reproduction policy conflicts with blanket reuse claims.
    if re.search(r"sansad\.in|lok sabha secretariat|rajya sabha secretariat|parliament of india",source,re.I):return None
    if not get("Artist") and license.lower()!="public domain":return None
    if get("Restrictions"):return None
    return dict(license=license,license_url=get("LicenseUrl"),artist=get("Artist"),credit=get("Credit"))
def main():
    out=ROOT/"portrait-release";out.mkdir(exist_ok=True);(out/"images").mkdir(exist_ok=True)
    idx={}
    for row in candidates():
        k=identity(row["name"]["value"],row["birth"]["value"])
        idx.setdefault(k,set()).add((row["person"]["value"],row["image"]["value"]))
    members=list(csv.DictReader((ROOT/"data/external/knowmoreindia/members_ls18.csv").open(encoding="utf-8-sig")))
    records=[];skipped={}
    for m in members:
        if m["status"].strip().casefold()!="sitting":continue
        k=identity(m["name"],m["date_of_birth"])
        choices=idx.get(k,set())
        if not m["date_of_birth"] or len({p for p,i in choices})!=1:
            skipped["unresolved_identity"]=skipped.get("unresolved_identity",0)+1;continue
        ok=False
        for person,uri in sorted(choices):
            try:
                filename=urllib.parse.unquote(uri.rsplit("/",1)[-1])
                info=image_info(filename);time.sleep(.3)
                rights=approved(info)
                if not rights:continue
                u=info.get("thumburl") or info["url"]
                if urllib.parse.urlparse(u).hostname!="upload.wikimedia.org":continue
                data=request(u,2_000_000)
                ext=".jpg" if data.startswith(b"\xff\xd8\xff") else ".png" if data.startswith(b"\x89PNG\r\n\x1a\n") else None
                if not ext:continue
                path="images/ls-"+m["member_no"]+ext
                (out/path).write_bytes(data)
                records.append(dict(namespace="knowmoreindia-ls-member-no",source_member_id=m["member_no"],name=m["name"],wikidata=person,identity_evidence="unique parliamentary role + normalized name + exact birth date",source_file=info["descriptionurl"],original_url=info["url"],download_url=u,path=path,sha256=hashlib.sha256(data).hexdigest(),bytes=len(data),**rights))
                ok=True;break
            except Exception as e:print("Portrait unavailable",m["member_no"],type(e).__name__)
        if not ok:skipped["no_approved_download"]=skipped.get("no_approved_download",0)+1
        time.sleep(.3)
    if not records:raise ValueError("No independently licensed portrait downloads")
    manifest=dict(scope="LS18 source-reported sitting profiles, exact name and birth-date matches only",downloaded=len(records),skipped=skipped,records=records)
    (out/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n")
    with zipfile.ZipFile(out/"portraits.zip","w",zipfile.ZIP_DEFLATED) as z:
        z.write(out/"manifest.json","manifest.json")
        for r in records:z.write(out/r["path"],r["path"])
    print("Downloaded portraits",len(records),"skipped",skipped)
if __name__=="__main__":main()
