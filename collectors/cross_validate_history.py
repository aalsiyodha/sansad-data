"""Cross-source historical membership evidence; aggregate-only CI, no automatic identity decisions."""
import argparse,csv,gzip,io,json
from collections import Counter,defaultdict
from pathlib import Path
from collectors.identity_evidence import key
from collectors.common import state,write_json
from collectors.election_source_probe import pins,inspect
from collectors.enrichment_source_probe import BIO_COMMIT,BIO_PINS,inspect_bio
from collectors.official_roster_probe import acquire as roster
from collectors.source_runtime import run,private_path

# General election cohorts, not every by-election or nomination.
YEARS={1:1951,2:1957,3:1962,4:1967,5:1971,6:1977,7:1980,8:1984,9:1989,10:1991,11:1996,12:1998,13:1999,14:2004,15:2009,16:2014,17:2019,18:2024}
def geo(value):
    return key(state(value)) if isinstance(value,str) and value.strip() else ""
def election_rows(raw,p):
    inspect(raw,p)
    if p["gzip"]:
        with gzip.GzipFile(fileobj=io.BytesIO(raw)) as f:data=f.read(80_000_001)
    else:data=raw
    out=[]
    for r in csv.DictReader(io.StringIO(data.decode("utf-8-sig"),newline="")):
        if None in r or any(v is None for v in r.values()):continue
        try:y=int(r[p["year"]]);position=int(r.get("Position",r.get("#","")))
        except (TypeError,ValueError):continue
        if position!=1:continue
        name=r[p["name"]].strip()
        if not name or key(name) in ("nota","above none of the"):continue
        out.append({"year":y,"name":name,"state":r.get("State_Name",r.get("STATE","")),"constituency":r.get("Constituency_Name",r.get("PC","")),"party":r.get("Party",r.get("PARTY","")),"pid":r.get("pid",""),"source":p["id"]})
    if not out:raise ValueError("no first-position rows")
    return out
def election_acquire(transport,source_id):
    p=pins()[source_id];raw,stamp=transport(p["url"])
    return election_rows(raw,p)
def bio_acquire(transport):
    out=[]
    for filename in BIO_PINS:
        url="https://raw.githubusercontent.com/in-rolls/indian_politician_bios/"+BIO_COMMIT+"/data/"+filename
        raw,stamp=transport(url);inspect_bio(raw,filename)
        for r in csv.DictReader(io.StringIO(raw.decode("utf-8-sig"),newline="")):
            out.append({"snapshot":filename,"name":r.get("Name",""),"state":r.get("State from which I am elected") or r.get("State Name",""),"constituency":r.get("Constituency from which I am elected",""),"party":r.get("Party Name") or r.get("Political party name",""),"mpcode":r["mpcode"]})
    return out
def signature(r):
    return (key(r.get("name")),geo(r.get("state")),key(r.get("constituency")))
def compare(left,right,require_seat=True):
    """Exact multi-field observations, one-to-one only; missing/conflict not disproval."""
    def indexes(rows):
        full=defaultdict(list);names=defaultdict(list)
        for i,r in enumerate(rows):
            n,s,c=signature(r)
            if n:names[n].append(i)
            k=(n,s,c) if require_seat else (n,s)
            if all(k):full[k].append(i)
        return full,names
    a,an=indexes(left);b,bn=indexes(right)
    counts=Counter();matched=set();matched_right=set();pid_matches=0;party_agree=0;party_conflict=0
    for k,ii in a.items():
        jj=b.get(k,[])
        if len(ii)==len(jj)==1:
            i,j=ii[0],jj[0];matched.add(i);matched_right.add(j)
            p=right[j].get("pid","")
            if p and p.strip().casefold() not in ("na","nan","null"):pid_matches+=1
            lp,rp=key(left[i].get("party")),key(right[j].get("party"))
            if lp and rp:
                if lp==rp:party_agree+=1
                else:party_conflict+=1
        elif jj:counts["ambiguous_full_key"]+=len(ii)
    for i,r in enumerate(left):
        if i in matched:continue
        n,s,c=signature(r)
        if n and n in bn:counts["unmatched_with_exact_name"]+=1
        else:counts["unmatched_without_exact_name"]+=1
    return {"left_rows":len(left),"right_rows":len(right),"unique_exact_context_matches":len(matched),"right_rows_matched":len(matched_right),"matched_reported_pid":pid_matches,"party_label_agreement":party_agree,"party_label_difference":party_conflict,**dict(counts),"verified_identity_links_created":0}
def main():
    p=argparse.ArgumentParser();p.add_argument("output",type=Path);p.add_argument("--terms",nargs="+",type=int,choices=range(1,19),required=True);a=p.parse_args()
    target=private_path(a.output)
    elections={s:run(s,"winner-cross-validation",{"source_id":s},election_acquire) for s in pins()}
    bios=run("indian-politician-bios","bio-cross-validation",{},bio_acquire)
    local=json.loads(Path("data/member-profiles.json").read_text())
    report={"scope":"diagnostic only; election winner is not entire term membership; shared ECI lineage for election sources","terms":{},"comparisons":[],"failed_terms":[],"verified_identity_links_created":0}
    for term in a.terms:
        year=YEARS[term]
        try:rows=roster("LS",term,False)
        except Exception as exc:
            report["failed_terms"].append({"term":term,"error":type(exc).__name__});continue
        report["terms"][str(term)]={"source_rows":len(rows),"election_year":year}
        for source,allrows in elections.items():
            cohort=[r for r in allrows if r["year"]==year]
            if cohort:report["comparisons"].append(dict(compare(rows,cohort),term=term,left="digital-sansad",right=source,comparison="name+state+seat"))
        for snapshot,t in [("loksabha_2014.csv",15),("loksabha_2015.csv",16)]:
            if term==t:report["comparisons"].append(dict(compare(rows,[r for r in bios if r["snapshot"]==snapshot]),term=term,left="digital-sansad",right=snapshot,comparison="name+state+seat"))
        if term==18:report["comparisons"].append(dict(compare(rows,local),term=term,left="digital-sansad",right="published-kmi-ls18",comparison="name+state+seat"))
    # Election sources share ECI lineage; this is transcription agreement only.
    for term in a.terms:
        y=YEARS[term]
        l=[r for r in elections["tcpd-election-archive"] if r["year"]==y];r=[r for r in elections["datameet-elections"] if r["year"]==y]
        if l and r:report["comparisons"].append(dict(compare(l,r),term=term,left="tcpd-election-archive",right="datameet-elections",comparison="shared-ECI-lineage"))
    write_json(target,report)
    print(json.dumps(report,sort_keys=True),flush=True)
    if not report["terms"]:raise RuntimeError("no official partitions acquired")
if __name__=="__main__":main()
