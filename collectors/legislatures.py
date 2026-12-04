"""Explicit institution, term and boundary configuration; never infer a future delimitation."""
import json,pathlib,collections
ROOT=pathlib.Path(__file__).resolve().parents[1]
def config():return json.loads((ROOT/"config/legislatures.json").read_text())
def roster_limits(cfg=None):
    cfg=cfg or config()
    houses={i["id"]:i["house"] for i in cfg["institutions"]}
    terms={t["id"]:t for t in cfg["terms"]}
    result={}
    for key in cfg["active_roster"]:
        t=terms[key];house=houses[t["institution_id"]]
        if house in result:raise ValueError("Ambiguous active legacy house")
        result[house]=(t["minimum_snapshot_records"],t["maximum_snapshot_records"])
    return result
def check_coverage(rows,cfg=None):
    limits=roster_limits(cfg);counts=collections.Counter(r["house"] for r in rows)
    if set(counts)!=set(limits) or any(not lo<=counts[h]<=hi for h,(lo,hi) in limits.items()):raise ValueError("Unexpected house coverage "+str(dict(counts)))
    return dict(counts)
def boundary(edition_id):
    return next(x for x in config()["boundary_editions"] if x["id"]==edition_id)

def active_term(house,cfg=None):
    cfg=cfg or config()
    ids={i["id"] for i in cfg["institutions"] if i["house"]==house}
    terms=[t for t in cfg["terms"] if t["id"] in cfg["active_roster"] and t["institution_id"] in ids]
    if len(terms)!=1:raise ValueError("Expected one active term")
    return terms[0]
