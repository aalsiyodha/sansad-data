"""Explicit reviewed decisions; never infer identity from name or a queue score."""
import argparse,json
from pathlib import Path
from collectors.foundation_v1 import registry,source_url
def apply(people,existing,queue,decisions):
    candidates={(r["namespace"],r["external_id"],r["candidate_person_id"]):r for r in queue}
    output=list(existing)
    _,accepted=registry(people,output)
    seen=set()
    for d in decisions:
        k=(d["namespace"],d["external_id"],d["person_id"])
        if k not in candidates or k in seen: raise ValueError("unknown or duplicate decision")
        seen.add(k)
        if d.get("decision") not in ("accept","reject"): raise ValueError("explicit decision required")
        urls=d.get("evidence_urls",[])
        if len(set(urls))<2 or not d.get("reason","").strip(): raise ValueError("independent evidence and reason required")
        for url in urls: source_url(url)
        if not any(url!=candidates[k].get("source_url") for url in urls): raise ValueError("additional evidence required")
        if not d.get("reviewed_by") or not d.get("reviewed_on"): raise ValueError("reviewer and date required")
        from collectors.historical_contracts import iso
        iso(d["reviewed_on"])
        entry=dict(d,review_status="verified" if d["decision"]=="accept" else "rejected",evidence_url=urls[0])
        if entry in output: continue
        if any((r["namespace"],r["external_id"],r["person_id"])==k and r.get("review_status")=="rejected" for r in output) and d["decision"]=="accept":
            raise ValueError("rejected link requires explicit correction procedure")
        if k[:2] in accepted and (d["decision"]=="reject" and accepted[k[:2]]==k[2] or d["decision"]=="accept" and accepted[k[:2]]!=k[2]):
            raise ValueError("existing verified link requires explicit correction procedure")
        output.append(entry)
        _,accepted=registry(people,output)
    return output
def main():
    p=argparse.ArgumentParser()
    p.add_argument("queue",type=Path);p.add_argument("decisions",type=Path);p.add_argument("output",type=Path)
    a=p.parse_args()
    def read(path): return json.loads(path.read_text(encoding="utf-8"))
    out=apply(read(Path("data/people.json")),read(a.output) if a.output.exists() else [],read(a.queue),read(a.decisions))
    tmp=a.output.with_suffix(".tmp");tmp.write_text(json.dumps(out,sort_keys=True,indent=2)+"\n",encoding="utf-8");tmp.replace(a.output)
if __name__=="__main__":main()
