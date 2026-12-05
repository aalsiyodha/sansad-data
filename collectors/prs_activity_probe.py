"""Limited PRS pilot, no record redistribution pending source rights review."""
import argparse
from datetime import datetime
import hashlib
import html
import json
from pathlib import Path
import re
from collectors.common import write_json

BASE="https://prsindia.org"
SEGMENTS={"LS":"18th-lok-sabha","RS":"rajya-sabha"}
def clean(value):return " ".join(html.unescape(re.sub(r"<[^>]+>"," ",value)).split())
def listing(raw,house):
    seg=SEGMENTS[house]
    out={}
    for row in re.split(r'<div[^>]*class="[^"]*views-row',raw)[1:]:
        a=re.search(r'<a href="/mptrack/'+seg+r'/([a-z0-9-]+)"[^>]*>\s*([^<]+?)\s*</a>',row)
        if not a:continue
        c=re.search(r"Debates Total\s*(\d+)\s*Questions\s*(\d+)\s*Pvt Member Bills\s*(\d+)",clean(row))
        out[a[1]]={"namespace":"prs-"+house.lower()+"-profile","source_member_id":a[1],"name":clean(a[2]),"house":house,"source_url":BASE+"/mptrack/"+seg+"/"+a[1],"debates":int(c[1]) if c else None,"questions":int(c[2]) if c else None,"private_member_bills":int(c[3]) if c else None,"person_id":None}
    return list(out.values())
def profile(raw):
    i=raw.find("field-name-field-attendance field-type-text")
    m=re.search(r"(\d+(?:\.\d+)?)\s*%",clean(raw[i:i+200])) if i>=0 else None
    attendance=float(m[1]) if m else None
    if attendance is not None and not 0<=attendance<=100:raise ValueError("invalid attendance")
    period=re.search(r"period from\s*(\d{2}-\d{2}-\d{4})\s*to\s*(\d{2}-\d{2}-\d{4})",clean(raw))
    dates=[datetime.strptime(x,"%d-%m-%Y").date().isoformat() for x in period.groups()] if period else [None,None]
    if dates[0] and dates[0]>dates[1]:raise ValueError("invalid period")
    return {"attendance_pct":attendance,"period_start":dates[0],"period_end":dates[1]}
def acquire(transport):
    rows=[]
    for house,seg in SEGMENTS.items():
        url=BASE+"/mptrack/"+seg+"?page=1"
        raw,stamp=transport(url)
        members=listing(raw.decode("utf-8"),house)
        if not members:raise ValueError("listing schema drift")
        for member in members[:2]:
            content,profile_stamp=transport(member["source_url"])
            rows.append(dict(member,**profile(content.decode("utf-8")),listing_url=url,listing_sha256=hashlib.sha256(raw).hexdigest(),profile_sha256=hashlib.sha256(content).hexdigest(),retrieved_on=profile_stamp,listing_retrieved_on=stamp,redistribution="review"))
    return rows

def main():
    p=argparse.ArgumentParser();p.add_argument("output",type=Path);a=p.parse_args()
    from collectors.source_runtime import run
    rows=run("prs-mptrack","pilot",{},acquire)
    write_json(a.output,rows)
    print(json.dumps({"sample_profiles":len(rows),"attendance_present":sum(r["attendance_pct"] is not None for r in rows),"reporting_period_present":sum(bool(r["period_end"]) for r in rows),"publication":False}))
if __name__=="__main__":main()
