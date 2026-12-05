"""CC0 secondary-source politician identifiers; no automatic canonical linking."""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import urlencode
from collectors.common import write_json
from collectors.source_policy import validate,release_allowed

QUERY="""SELECT DISTINCT ?p ?en ?hi ?prs WHERE {
  ?p wdt:P39 wd:Q125498038 .
  ?p rdfs:label ?en . FILTER(LANG(?en)="en")
  OPTIONAL { ?p rdfs:label ?hi . FILTER(LANG(?hi)="hi") }
  OPTIONAL { ?p wdt:P4978 ?prs . }
}"""
URL="https://query.wikidata.org/sparql?"+urlencode({"query":QUERY,"format":"json"})

def parse(payload,stamp,sha):
    result={}
    for b in payload["results"]["bindings"]:
        uri=b["p"]["value"]
        q=uri.rsplit("/",1)[-1]
        if not re.fullmatch(r"Q[1-9][0-9]*",q) or not uri.startswith("http://www.wikidata.org/entity/"):raise ValueError("unexpected Wikidata identity")
        r=result.setdefault(q,{"namespace":"wikidata","source_member_id":q,"person_id":None,"source_url":"https://www.wikidata.org/wiki/"+q,"retrieved_on":stamp,"source_sha256":sha,"names":[],"identifiers":[{"scheme":"wikidata","identifier":q}],"position_claim":"Q125498038","license":"CC0-1.0"})
        for code,lang in (("en","en"),("hi","hi")):
            if code in b:
                item={"language":lang,"name":b[code]["value"]}
                if item not in r["names"]:r["names"].append(item)
        if "prs" in b:
            item={"scheme":"wikidata-P4978","identifier":b["prs"]["value"]}
            if item not in r["identifiers"]:r["identifiers"].append(item)
    return [result[k] for k in sorted(result)]

def acquire(transport):
    raw,stamp=transport(URL)
    return parse(json.loads(raw),stamp,hashlib.sha256(raw).hexdigest())

def main():
    p=argparse.ArgumentParser();p.add_argument("output",type=Path);a=p.parse_args()
    manifest=validate(json.loads(Path("config/source-manifests.json").read_text()))
    if not release_allowed(manifest["wikidata-positions"]):raise ValueError("missing release permission")
    from collectors.source_runtime import run
    rows=run("wikidata-positions","ls18",{},acquire)
    if not rows:raise ValueError("empty Wikidata result")
    prs=defaultdict(set)
    for r in rows:
        for i in r["identifiers"]:
            if i["scheme"]=="wikidata-P4978":prs[i["identifier"]].add(r["source_member_id"])
    write_json(a.output,{"source":"Wikidata structured data (CC0)","query":QUERY,"observations":rows,"quality":{"qid_count":len(rows),"hindi_labels":sum(any(n["language"]=="hi" for n in r["names"]) for r in rows),"prs_ids":len(prs),"prs_id_conflicts":sum(len(q)>1 for q in prs.values()),"verified_person_links":0}})
    print(json.dumps({"qid_count":len(rows),"prs_ids":len(prs),"verified_person_links":0}))
if __name__=="__main__":main()
