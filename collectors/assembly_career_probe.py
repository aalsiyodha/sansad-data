"""Read pinned assembly results; source PID is a candidate crosswalk, never a canonical ID."""
import argparse,csv,gzip,hashlib,io,json
from collections import Counter
from pathlib import Path
from collectors.common import write_json
from collectors.source_runtime import private_path
PINS={"historical":"1d1fa2b83491acdf044798f08f245befb5877a63","recent":"f80ce95e13f31ceb7c73c1e072a4975fc02b85d1","parliament":"95b0643df51e36da50c899b5cdeb202cb01930fa"}
def read(raw,kind):
    if hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()!=PINS[kind]:raise ValueError("pin mismatch")
    reader=csv.DictReader(io.TextIOWrapper(gzip.GzipFile(fileobj=io.BytesIO(raw)),encoding="utf-8-sig",newline=""))
    required={"State_Name","Year","Assembly_No","Constituency_No","Constituency_Name","Candidate","Position","pid","Election_Type"}
    if not required.issubset(reader.fieldnames or []):raise ValueError("unexpected election columns")
    for r in reader:
        if r["Position"].strip()!="1" or r["Candidate"].strip().upper() in ("NOTA","NONE OF THE ABOVE"):continue
        pid=r["pid"].strip()
        if pid.casefold() in ("","na","nan","null","none"):pid=None
        yield dict(source_pid=pid,person_id=None,name=r["Candidate"],state=r["State_Name"],year=int(r["Year"]),assembly_number=r["Assembly_No"],constituency_number=r["Constituency_No"],constituency=r["Constituency_Name"],election_type=r["Election_Type"],source_blob_sha=PINS[kind],house="LS" if kind=="parliament" else "VS",result="first_position_source_reported",membership_verified=False,age_at_election_raw=r.get("Age") or None)
def summarize(rows,parliament):
    by_pid={}
    for r in rows:
        if r["source_pid"]:by_pid.setdefault(r["source_pid"],[]).append(r)
    links=[]
    for p in parliament:
        for a in by_pid.get(p["source_pid"],[]):
            if a["year"]<p["year"]:
                links.append(dict(source_pid=p["source_pid"],assembly=a,parliament=p,review_status="source_pid_candidate_not_verified"))
    return dict(winner_observations=len(rows),by_state=dict(Counter(r["state"] for r in rows)),reported_pid_rows=sum(bool(r["source_pid"]) for r in rows),distinct_reported_pids=len(by_pid),prior_assembly_winner_candidate_pairs=len(links),verified_links=0),links
def main():
    p=argparse.ArgumentParser();p.add_argument("historical",type=Path);p.add_argument("recent",type=Path);p.add_argument("parliament",type=Path);p.add_argument("output",type=Path);a=p.parse_args()
    target=private_path(a.output)
    if target.exists():raise ValueError("output exists")
    rows=list(read(a.historical.read_bytes(),"historical"))+list(read(a.recent.read_bytes(),"recent"))
    qa,links=summarize(rows,list(read(a.parliament.read_bytes(),"parliament")))
    write_json(target,{"winner_observations":rows,"prior_assembly_candidates":links,"quality":qa})
    print(json.dumps(qa,sort_keys=True))
if __name__=="__main__":main()
