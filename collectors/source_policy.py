"""Validate source policy and fail closed for release permissions."""
import importlib.util
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

def validate(manifest):
    if manifest.get("schema_version")!=1: raise ValueError("unknown manifest version")
    seen=set()
    for row in manifest["sources"]:
        key=row["id"]
        if not re.fullmatch(r"[a-z0-9-]+",key) or key in seen: raise ValueError("bad source id")
        seen.add(key)
        u=urlsplit(row["url"])
        if u.scheme!="https" or not u.hostname or u.username or u.password: raise ValueError("bad source URL")
        if not row.get("publisher") or row["cadence"] not in ("weekly","manual","election"): raise ValueError("bad source policy")
        if row["redistribution"] not in ("review","allowed","restricted"): raise ValueError("unknown rights")
        if row["redistribution"]=="allowed" and not row.get("license_url"): raise ValueError("license evidence required")
        for field in ("adapter","diagnostic_adapter"):
            module=row.get(field)
            if module and (not module.startswith("collectors.") or importlib.util.find_spec(module) is None): raise ValueError("unknown adapter: "+str(module))
        if "runtime" in row:
            r=row["runtime"]
            required={"enabled","allowed_hosts","requests_per_minute","retry_limit","max_requests_per_run","max_response_bytes","timeout_seconds","minimum_records","max_drop_fraction","quarantine_after_failures","raw_storage","contract_version"}
            if set(r)!=required or type(r["enabled"]) is not bool or r["raw_storage"]!="private-only" or not r["contract_version"]:raise ValueError("invalid runtime contract")
            if not isinstance(r["allowed_hosts"],list) or u.hostname not in r["allowed_hosts"] or any(not isinstance(h,str) or not re.fullmatch(r"[a-z0-9.-]+",h) for h in r["allowed_hosts"]):raise ValueError("invalid source hosts")
            for field,lo,hi in (("requests_per_minute",1,60),("retry_limit",0,4),("max_requests_per_run",1,200),("max_response_bytes",1,16000000),("timeout_seconds",1,120),("minimum_records",1,100000),("quarantine_after_failures",1,10)):
                if type(r[field]) is not int or not lo<=r[field]<=hi:raise ValueError("runtime bound: "+field)
            if type(r["max_drop_fraction"]) not in (float,int) or not 0<=r["max_drop_fraction"]<=0.5:raise ValueError("invalid drop threshold")
        if "minimum_current_records" in row and (type(row["minimum_current_records"]) is not int or row["minimum_current_records"]<1): raise ValueError("invalid minimum")
    return {r["id"]:r for r in manifest["sources"]}

def release_allowed(source):
    return source["redistribution"]=="allowed" and bool(source.get("license_url"))

def main():
    manifest=json.loads(Path("config/source-manifests.json").read_text())
    rows=validate(manifest)
    print(json.dumps({"manifest_count":len(rows),"release_allowed":sum(release_allowed(s) for s in rows.values())}))
if __name__=="__main__": main()
