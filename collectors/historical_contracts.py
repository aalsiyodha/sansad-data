"""Conservative contracts for independent historical observations."""
from datetime import date
import re
from urllib.parse import urlsplit

def evidence(r):
    u=urlsplit(r.get("source_url") or "")
    if u.scheme!="https" or not u.hostname or u.username or u.password or not r.get("source_record_id"):
        raise ValueError("source evidence required")

def iso(v):
    if v is None: return None
    if not isinstance(v,str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}",v):
        raise ValueError("ISO date required")
    return date.fromisoformat(v)

def membership(r):
    evidence(r)
    term=r.get("lok_sabha_number")
    if r.get("house")=="LS":
        if type(term) is not int or term<1: raise ValueError("LS term required")
    elif r.get("house")=="RS":
        if term is not None: raise ValueError("RS cannot have LS term")
    else: raise ValueError("unknown house")
    a,b=iso(r.get("start_date")),iso(r.get("end_date"))
    if a and b and b<a: raise ValueError("reversed membership")
    return r

def election(r):
    evidence(r)
    if r.get("election_type") not in ("general","by_election","indirect","unknown"): raise ValueError("election type")
    if r.get("result") not in ("elected","not_elected","withdrawn","rejected","unknown"): raise ValueError("result")
    v=r.get("votes")
    if v is not None and (type(v) is not int or v<0): raise ValueError("votes")
    return r

def cabinet_event(r):
    evidence(r)
    if not r.get("government_id") or not r.get("source_minister_name"): raise ValueError("government and minister required")
    if r.get("event_type") not in ("appointment","portfolio_assigned","portfolio_removed","resignation","dismissal","death","snapshot","rank_change"): raise ValueError("event type")
    iso(r.get("document_date")); iso(r.get("effective_date"))
    if r["event_type"] in ("portfolio_assigned","portfolio_removed") and not r.get("office_id"): raise ValueError("portfolio required")
    return r

def pin_candidates(pin,edition,candidates):
    if not isinstance(pin,str) or not re.fullmatch(r"[1-9][0-9]{5}",pin) or not edition: raise ValueError("invalid geography")
    seen=set()
    for c in candidates:
        if c.get("boundary_edition")!=edition or not c.get("seat_id") or c["seat_id"] in seen: raise ValueError("wrong edition or duplicate seat")
        seen.add(c["seat_id"]); evidence(c)
    return {"pin":pin,"boundary_edition":edition,"candidates":candidates,"status":"unmatched" if not candidates else ("single_candidate_unverified" if len(candidates)==1 else "ambiguous"),"voter_eligibility_verified":False}
