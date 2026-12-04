"""Import public representative identity data from RTI Wiki (CC BY 4.0).
Contact users through the official directory; do not republish bulk personal addresses.
"""
import csv, io, json, pathlib, re, urllib.request, datetime
try:
    from .common import fetch, state as normalize_state, write_json, factual_rows
except ImportError:
    from common import fetch, state as normalize_state, write_json, factual_rows
ROOT=pathlib.Path(__file__).resolve().parents[1]
BASE="https://righttoinformation.wiki/static/data/csv/"
def clean(s): return re.sub(r"[^a-z0-9]","",s.lower())
def get(row,*keys):
    return next((row[clean(k)].strip() for k in keys if row.get(clean(k)) and row[clean(k)].strip()),"")
def parse(raw,house):
    out=[]
    for entry in csv.DictReader(io.StringIO(raw)):
        row={clean(k):v for k,v in entry.items() if k and isinstance(v,str)}
        name=get(row,"name","mp_name","member_name","full_name")
        state=get(row,"state","state_name","state_ut")
        party=get(row,"party","party_name","political_party")
        status=get(row,"membership_status","status").lower()
        if status and status not in ("sitting","current","active","member"): continue
        if not name or not state or not party: continue
        state=normalize_state(state)
        out.append(dict(name=name,state=state,party=party,house=house,constituency=get(row,"constituency","constituency_name") if house=="LS" else "",source="https://sansad.in/"+house.lower()+"/members",emails=[]))
    return out
def main():
    members=[]
    for house,file,minimum in [("LS","lok-sabha-members.csv",480),("RS","rajya-sabha-members.csv",210)]:
        raw=fetch(BASE+file,limit=10_000_000).decode("utf-8-sig")
        rows=parse(raw,house)
        keys={(r["name"].casefold(),r["state"].casefold(),r["constituency"].casefold()) for r in rows}
        if len(rows)!=len(keys) or not minimum<=len(rows)<= (543 if house=="LS" else 245):
            raise ValueError(f"{house}: unexpected or duplicate records: {len(rows)}")
        for row in rows: row['retrieved_url']=BASE+file
        members.extend(rows)
    members.sort(key=lambda r:(r["house"],r["name"].casefold()))
    data=ROOT/"data"
    data.mkdir(exist_ok=True)
    stamp=datetime.date.today().isoformat()
    payload=dict(complete=False,updated=stamp,source="RTI Wiki — righttoinformation.wiki (CC BY 4.0); import date, not independent membership verification",members=members)
    path=data/"raw/rtiw.json"
    previous=json.loads(path.read_text()) if path.exists() else {}
    if factual_rows(previous.get("members",[]))!=factual_rows(members): write_json(path,payload)
    print(f"Imported {len(members)} records; verify membership against official sources.")
if __name__=="__main__": main()
