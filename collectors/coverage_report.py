"""Report source-observed LS coverage, not completeness."""
import json
from pathlib import Path
from collections import defaultdict

def report(rows):
    terms=defaultdict(list)
    for row in rows:
        term=row.get("term",row.get("lok_sabha_number"))
        if row.get("house")=="LS" and type(term) is int:
            terms[term].append(row)
    return [{"lok_sabha_number":n,"observations":len(terms[n]),"distinct_source_ids":len({(r.get("namespace"),r.get("source_member_id")) for r in terms[n] if r.get("source_member_id")}),"expected_memberships":None,"complete_historical_roster":False,"coverage_status":"partial_source_observations" if terms[n] else "not_collected"} for n in range(1,19)]

def main():
    root=Path("data")
    rows=json.loads((root/"historical-memberships.json").read_text())
    out=root/"experimental/ls-coverage.json"
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(report(rows),indent=2)+"\n",encoding="utf-8")
if __name__=="__main__": main()
