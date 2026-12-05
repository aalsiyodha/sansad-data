"""Independent temporal relationships; no inferred historical facts."""
from collectors.temporal import interval, seat_slot
from collectors.historical_contracts import evidence

def affiliation(row):
    evidence(row)
    if not row.get("person_id") or not row.get("party_id"): raise ValueError("person and party required")
    return dict(row,**interval(row.get("start_date"),row.get("end_date")))

def territory_lineage(row):
    evidence(row)
    if not row.get("predecessor_id") or not row.get("successor_id") or row["predecessor_id"]==row["successor_id"]:
        raise ValueError("invalid territorial relationship")
    return dict(row,**interval(row.get("start_date"),row.get("end_date")))

def historical_seat(row):
    evidence(row)
    seat_slot(row.get("boundary_edition"),row.get("constituency_id"),row.get("seat_slot"))
    if row.get("social_reservation") not in (None,"GEN","SC","ST"): raise ValueError("unknown social reservation")
    if row.get("women_reserved") not in (None,True,False): raise ValueError("invalid gender reservation")
    return row
