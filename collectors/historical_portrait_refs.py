"""Acquire historical official portrait references without publishing unreviewed joins."""
import argparse,json
from collectors.official_roster_probe import acquire
from collectors.portrait_index import official_url
def main():
    p=argparse.ArgumentParser();p.add_argument("--terms",nargs="+",type=int,choices=range(1,19),required=True);a=p.parse_args()
    refs=set();counts={};failed=[]
    for term in a.terms:
        try:
            rows=acquire("LS",term,False)
            found={(r["namespace"],r["source_member_id"],r["portrait_url"]) for r in rows if official_url(r.get("portrait_url"))}
            refs.update(found);counts[str(term)]={"members":len(rows),"portrait_references":len(found)}
        except Exception as exc:failed.append({"term":term,"error":type(exc).__name__})
    print(json.dumps({"coverage":counts,"distinct_source_portrait_references":len(refs),"failed_terms":failed,"published":False}))
    if not counts:raise RuntimeError("No historical partitions acquired")
if __name__=="__main__":main()
