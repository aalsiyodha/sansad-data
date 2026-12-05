"""Explainable candidate ranking. Never accepts or merges identities."""
from collections import defaultdict
from difflib import SequenceMatcher
import re
import unicodedata

RULE="sd-review-v1"
TITLES={"shri","sri","smt","dr","adv","prof","mr","mrs","ms","kumari","km"}

def key(value):
    # Preserve native-script combining marks; only remove leading titles.
    if not isinstance(value,str): return ""
    value=unicodedata.normalize("NFKC",value).casefold()
    tokens=re.sub(r"[.,_/\-]+"," ",value).split()
    while tokens and tokens[0] in TITLES: tokens.pop(0)
    return " ".join(sorted(tokens))

def compare(a,b):
    x,y=key(a.get("name")),key(b.get("name"))
    similarity=SequenceMatcher(None,x,y,autojunk=False).ratio() if x and y else 0
    signals={"name_similarity":round(similarity,4)}
    for field in ("state","constituency","party","house"):
        u,v=key(a.get(field)),key(b.get(field))
        signals[field]=None if not u or not v else u==v
    signals["rule_version"]=RULE
    signals["corroborating"]=sum(signals[f] is True for f in ("state","constituency","party"))
    signals["review_priority"]="strong_candidate" if similarity==1 and signals["state"] is True and signals["constituency"] is True else "review"
    if similarity<0.75 or signals["house"] is False: signals["review_priority"]="conflict_or_weak"
    return signals

def candidates(official,local,rejected=()):
    blocked=defaultdict(list)
    for p in local:
        blocked[(p.get("house"),key(p.get("state")))].append(p)
    denied=set(rejected)
    out=[]
    for row in official:
        for p in blocked[(row["house"],key(row.get("state")))]:
            pair=(row["namespace"],row["source_member_id"],p["person_id"])
            if pair in denied: continue
            ev=compare(row,p)
            if ev["name_similarity"]<0.75: continue
            if ev["corroborating"]<1: continue
            out.append({"namespace":pair[0],"external_id":pair[1],"candidate_person_id":pair[2],
                "candidate_evidence":ev,"source_url":row["profile_url"],"review_status":"needs_independent_evidence",
                "decision":None,"reviewed_by":None,"reviewed_on":None,"evidence_urls":[]})
    return sorted(out,key=lambda r:(r["namespace"],r["external_id"],r["candidate_person_id"]))
