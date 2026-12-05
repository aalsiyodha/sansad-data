"""Fail-closed identity registry and profile projection (standard library only).
Reviewed links are explicit inputs, never inferred from display names.
Existing person IDs remain stable; unresolved observations remain separate.
"""
from collections import defaultdict
from datetime import date
import re
from urllib.parse import urlsplit

def source_url(value):
    u = urlsplit(value or "")
    if u.scheme != "https" or not u.hostname or u.username or u.password:
        raise ValueError("HTTPS evidence URL required")
    return value

def unique(rows, key):
    out = {}
    for row in rows:
        k = key(row)
        if not k or k in out:
            raise ValueError(f"missing or duplicate key: {k}")
        out[k] = row
    return out

def registry(people, links):
    persons = unique(people, lambda r: r["id"])
    accepted = {}
    for row in links:
        if row.get("review_status") != "verified":
            continue
        if row["person_id"] not in persons:
            raise ValueError("unknown person")
        if not row.get("namespace") or not row.get("external_id"):
            raise ValueError("empty external identifier")
        if row["namespace"] == "rti-wiki-observation-key":
            raise ValueError("observation key cannot establish identity")
        source_url(row.get("evidence_url"))
        if not row.get("reviewed_by") or not row.get("reviewed_on"):
            raise ValueError("review provenance required")
        date.fromisoformat(row["reviewed_on"])
        key = (row["namespace"], row["external_id"])
        if key in accepted and accepted[key] != row["person_id"]:
            raise ValueError("conflicting verified identity")
        accepted[key] = row["person_id"]
    return persons, accepted

def project_profiles(people, links, collections):
    persons, accepted = registry(people, links)
    profiles = {k: {"person_id": k, "name": v["name"],
                    "identity_status": "provisional", "external_ids": [],
                    "records": {name: [] for name in collections}}
                for k,v in persons.items()}
    for (ns, ext), pid in sorted(accepted.items()):
        profiles[pid]["external_ids"].append({"namespace": ns, "id": ext})
        profiles[pid]["identity_status"] = "reviewed_link"
    unresolved = []
    for kind, rows in collections.items():
        for row in rows:
            pid = accepted.get((row.get("namespace"), row.get("source_member_id")))
            if row.get("membership_contract_status") in ("quarantined","review_required") or not pid or (row.get("person_id") and row["person_id"] != pid):
                unresolved.append({"collection": kind, "record": row})
                continue
            profiles[pid]["records"][kind].append(row)
    return list(profiles.values()), unresolved

def validate_appointment(row):
    """Dates are source-reported calendar dates; same-day events allowed; unknown stays null."""
    source_url(row.get("source_url"))
    for k in ("government_id", "office_id", "source_record_id"):
        if not row.get(k):
            raise ValueError(f"missing {k}")
    start = date.fromisoformat(row["start_date"]) if row.get("start_date") else None
    end = date.fromisoformat(row["end_date"]) if row.get("end_date") else None
    if start and end and end < start:
        raise ValueError("invalid appointment interval")
    if row.get("rank") not in ("cabinet", "state_independent_charge", "state", "deputy", None):
        raise ValueError("unknown ministerial rank")
    return row

def validate_contact(row):
    source_url(row.get("source_url"))
    if row.get("scope") not in ("public_office", "public_political_correspondence"):
        raise ValueError("non-public correspondence")
    email = row.get("email", "")
    if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email):
        raise ValueError("invalid email syntax")
    date.fromisoformat(row["checked_on"])
    if row.get("status") not in ("source_listed", "domain_checked", "delivery_failure", "retired"):
        raise ValueError("unsupported verification status")
    return row
