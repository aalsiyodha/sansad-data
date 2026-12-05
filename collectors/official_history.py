"""Source-scoped LS histories and native-name observations; no public release."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
from collectors.common import write_json
from collectors.identity_evidence import key
from collectors.official_roster_probe import acquire

def term_report(term,rows):
    ids={r["source_member_id"] for r in rows}
    if not rows or len(ids)!=len(rows): raise ValueError("empty or duplicate term")
    if any(r["house"]!="LS" or r["lok_sabha_number"]!=term for r in rows): raise ValueError("wrong requested partition")
    # A name anchor is only a plausibility test, not proof of complete membership.
    anchors={1:("jawaharlal","nehru"),18:("narendra","modi")}
    tokens=anchors.get(term)
    anchor=None if tokens is None else any(set(tokens)<=set(key(r["name"]).split()) for r in rows)
    return {"requested_term":term,"records":len(rows),"anchor_present":anchor,"independently_verified":False}

def native_variants(english,hindi):
    def index(rows):
        out={}
        for r in rows:
            k=(r["namespace"],r["source_member_id"])
            if k in out: raise ValueError("duplicate native id")
            out[k]=r
        return out
    en,hi=index(english),index(hindi)
    result=[]
    for k in sorted(en.keys() & hi.keys()):
        r=hi[k]
        if re.search(r"[\u0900-\u097f]",r["name"]):
            result.append({"namespace":k[0],"source_member_id":k[1],"name":r["name"],"language":"hi","source_url":r["source_url"],"source_sha256":r["source_sha256"],"person_id":None})
    return result

def main():
    p=argparse.ArgumentParser()
    p.add_argument("directory",type=Path);p.add_argument("--terms",nargs="+",type=int,choices=range(1,19))
    p.add_argument("--native",action="store_true")
    a=p.parse_args();a.directory.mkdir(parents=True,exist_ok=True)
    if a.terms:
        reports=[];seen={}
        for term in a.terms:
            rows=acquire("LS",term,False)
            report=term_report(term,rows)
            ids=frozenset(r["source_member_id"] for r in rows)
            report["duplicate_partition_of"]=[t for t,v in seen.items() if v==ids]
            if report["duplicate_partition_of"]: raise ValueError("identical historical partitions")
            seen[term]=ids
            # Historical contact fields are deliberately excluded.
            write_json(a.directory/f"ls{term}.json",[{k:v for k,v in r.items() if k!="official_email"} for r in rows])
            reports.append(report);print(json.dumps(report),flush=True)
        write_json(a.directory/"coverage.json",reports)
    if a.native:
        en=acquire("LS")+acquire("RS")
        hi=acquire("LS",locale="hi")+acquire("RS",locale="hi")
        variants=native_variants(en,hi)
        write_json(a.directory/"native-names.json",variants)
        print(json.dumps({"native_names":len(variants),"by_namespace":dict(Counter(v["namespace"] for v in variants)),"verified_person_links":0}))
if __name__=="__main__": main()
