"""Read official roster endpoints; never overwrite published data.

Endpoint/field discovery credited to Neta Resume (docs/neta-resume-integration.md).
Historical LS parameters are exploratory until independently validated.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import urlencode

LS = "https://sansad.in/api_ls/member"
RS = "https://sansad.in/api_rs/member/sitting-members"

def official_email(value):
    values = value if isinstance(value,list) else [value]
    for raw in values:
        if not isinstance(raw,str): continue
        email = re.sub(r"\s+","",raw.lower().replace("[at]","@").replace("[dot]","."))
        if re.fullmatch(r"[a-z0-9._%+\-]+@(?:[a-z0-9\-]+\.)*sansad\.in",email):
            return email
    return None

def parse_page(data, house, term, url, retrieved_on, sha):
    if house not in ("LS","RS"): raise ValueError("unknown house")
    records_key, meta_key = ("membersDtoList","metaDatasDto") if house=="LS" else ("records","_metadata")
    if not isinstance(data,dict) or not isinstance(data.get(records_key),list) or not isinstance(data.get(meta_key),dict):
        raise ValueError("unexpected official roster response")
    pages=data[meta_key].get("totalPages")
    if type(pages) is not int or not 1<=pages<=100: raise ValueError("invalid pagination")
    from collectors.portrait_index import official_url
    rows=[]
    for r in data[records_key]:
        native=r.get("mpsno")
        name=r.get("mpFirstLastName" if house=="LS" else "name")
        if native is None or not re.fullmatch(r"[0-9]+",str(native)) or not isinstance(name,str) or not name.strip():
            raise ValueError("missing member identity")
        state=r.get("stateName" if house=="LS" else "state")
        rows.append({"namespace":"digital-sansad-"+house.lower()+"-mpsno","source_member_id":str(native),
            "name":name.strip(),"house":house,"lok_sabha_number":term if house=="LS" else None,
            "state":state,"constituency":r.get("constName") if house=="LS" else None,
            "party":(r.get("partySname") or r.get("partyFname")) if house=="LS" else (r.get("partyCode") or r.get("party")),
            "scheduled_term_raw":r.get("term") if house=="RS" else None,
            "portrait_url":official_url(r.get("imageUrl")),
            "official_email":official_email(r.get("email" if house=="LS" else "emailID")),
            "source_url":url,"profile_url":f"https://sansad.in/{house.lower()}/members?mpsno={native}",
            "retrieved_on":retrieved_on,"source_sha256":sha,"person_id":None,
            "source_record_id":f"{house}:{term or 'current'}:{native}"})
    return rows,pages

def _acquire(transport,house,term=18,sitting=True,locale='en'):
    if house not in ('LS','RS'):raise ValueError('invalid house')
    if locale not in ('en','hi'): raise ValueError('unsupported locale')
    result=[]; seen=set(); expected=None
    for page in range(1,101):
        params={"page":page,"size":100,"locale":locale}
        if house=="LS":
            params.update(loksabha=term,sitting=int(sitting),state="",party="",gender="",ageFrom="",ageTo="",noOfTerms="",searchText="",constituency="",month="")
        else:
            params.update(mpFlag=1,state="",party="",gender="",ageFrom="",ageTo="",terms="",search="",month="",minister="")
        url=(LS if house=="LS" else RS)+"?"+urlencode(params)
        raw,stamp=transport(url)
        rows,pages=parse_page(json.loads(raw),house,term,url,stamp,hashlib.sha256(raw).hexdigest())
        for row in rows: row["requested_locale"]=locale
        if expected is None: expected=pages
        if pages!=expected or not rows: raise ValueError("unstable or empty page")
        for row in rows:
            key=row["source_member_id"]
            if key in seen: raise ValueError("duplicate member in pagination")
            seen.add(key)
            result.append(row)
        if page==expected:
            if sitting and len(result)<(450 if house=='LS' else 180):raise ValueError('house coverage regression')
            return result
    raise ValueError("pagination limit exceeded")

def acquire(house,term=18,sitting=True,locale='en'):
    from collectors.source_runtime import run
    return run('digital-sansad-'+house.lower(),'current' if sitting else 'historical',dict(house=house,term=term,sitting=sitting,locale=locale),_acquire)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("output",type=Path)
    p.add_argument("--historical-term",type=int,choices=range(1,19))
    a=p.parse_args()
    if a.historical_term is not None:
        rows=acquire("LS",a.historical_term,False)
        minimum=1
    else:
        rows=acquire("LS")+acquire("RS")
        minimum=700
    if len(rows)<minimum: raise ValueError("unexpectedly small roster")
    if a.historical_term is None and (sum(r["house"]=="LS" for r in rows)<450 or sum(r["house"]=="RS" for r in rows)<180):
        raise ValueError("house coverage regression")
    a.output.parent.mkdir(parents=True,exist_ok=True)
    tmp=a.output.with_suffix(".tmp")
    tmp.write_text(json.dumps(rows,ensure_ascii=False,sort_keys=True)+"\n",encoding="utf-8")
    tmp.replace(a.output)
    print(json.dumps({"observations":len(rows),"official_emails":sum(bool(r["official_email"]) for r in rows),"complete_roster_independently_verified":False}))
if __name__=="__main__": main()
