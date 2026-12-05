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
        if "minimum_current_records" in row and (type(row["minimum_current_records"]) is not int or row["minimum_current_records"]<1): raise ValueError("invalid minimum")
    return {r["id"]:r for r in manifest["sources"]}

def release_allowed(source):
    return source["redistribution"]=="allowed" and bool(source.get("license_url"))

def main():
    manifest=json.loads(Path("config/source-manifests.json").read_text())
    rows=validate(manifest)
    print(json.dumps({"manifest_count":len(rows),"release_allowed":sum(release_allowed(s) for s in rows.values())}))
if __name__=="__main__": main()
