"""Provider-independent portrait references; no image fetching or identity inference."""
import argparse,json,uuid
from pathlib import Path
from urllib.parse import urlsplit
from collectors.foundation_v1 import registry
from collectors.common import write_json
from jsonschema import Draft202012Validator
ROOT=Path(__file__).resolve().parents[1]
NS=uuid.UUID("2144c8b4-3489-49f6-8f41-8b0ce1e2dcf2")
def official_url(value):
    if not isinstance(value,str):return None
    try:
        u=urlsplit(value)
        if u.scheme=="https" and u.hostname=="sansad.in" and u.port in (None,443) and not u.username and not u.password and not u.query and not u.fragment and u.path not in ("","/"):return value
    except ValueError:pass
    return None
def references(profiles,people,reviewed):
    _,accepted=registry(people,reviewed)
    out={}
    for p in profiles:
        url=official_url(p.get("portrait_url"))
        if not url:continue
        ns,mid=p["namespace"],p["source_member_id"]
        if ns not in ("knowmoreindia-ls-member-no","digital-sansad-ls-mpsno","digital-sansad-rs-mpsno") or not str(mid).isdigit():raise ValueError("invalid portrait subject")
        ident=str(uuid.uuid5(NS,json.dumps(["portrait",ns,mid,url],separators=(",",":"))))
        row=dict(portrait_id=ident,person_id=accepted.get((ns,mid)),subject={"scheme":ns,"identifier":mid},original_url=url,source_url=p.get("source_url") or p.get("source"),source_sha256=p.get("source_sha256"),source_blob_sha=p.get("source_blob_sha"),retrieved_on=p.get("retrieved_on"),identity_status="reviewed_link" if (ns,mid) in accepted else "source_reported",reuse_status="permission_required",license_url=None,delivery_url=None,asset_sha256=None)
        if ident in out and out[ident]!=row:raise ValueError("conflicting portrait observation")
        out[ident]=row
    return sorted(out.values(),key=lambda r:r["portrait_id"])
def validate(rows):
    schema=json.loads((ROOT/"schemas/portraits.schema.json").read_text())
    Draft202012Validator(schema).validate(rows)
    if len({r["portrait_id"] for r in rows})!=len(rows):raise ValueError("duplicate portrait")
    for r in rows:
        if not official_url(r["original_url"]):raise ValueError("unapproved source")
    return rows
def preferred_images(rows,people,reviewed):
    # Rights approval is deliberately not inferred from source URL, even for reviewed subjects.
    _,accepted=registry(people,reviewed)
    choices={}
    for r in rows:
        if r.get("reuse_status")!="approved" or not r.get("delivery_url") or not r.get("license_url") or not r.get("asset_sha256"):continue
        s=r["subject"];pid=accepted.get((s["scheme"],s["identifier"]))
        if not pid or pid!=r.get("person_id"):continue
        u=urlsplit(r["delivery_url"])
        if u.scheme!="https" or not u.hostname or u.username or u.password:continue
        choices.setdefault(pid,set()).add(r["delivery_url"])
    return {p:next(iter(v)) for p,v in choices.items() if len(v)==1}
def load(path):return json.loads(path.read_text(encoding="utf-8"))
def main():
    p=argparse.ArgumentParser();p.add_argument("--live",action="store_true");p.add_argument("--output",type=Path);a=p.parse_args()
    data=ROOT/"data";people=load(data/"people.json");reviewed=load(data/"reviewed-identity-registry.json")
    if a.live:
        from collectors.official_roster_probe import acquire
        from collectors.legislatures import active_term
        from collectors.source_runtime import private_path
        if not a.output:raise ValueError("private output required")
        target=private_path(a.output)
        if target.exists():raise ValueError("output exists")
        profiles=acquire("LS",active_term("LS")["number"])+acquire("RS")
    else:
        target=a.output or data/"portraits.json"
        profiles=load(data/"member-profiles.json")
    rows=validate(references(profiles,people,reviewed))
    write_json(target,rows)
    print(json.dumps({"references":len(rows),"by_namespace":{n:sum(r["subject"]["scheme"]==n for r in rows) for n in sorted({r["subject"]["scheme"] for r in rows})},"reviewed_links":sum(bool(r["person_id"]) for r in rows),"approved_images":0,"live_diagnostic":a.live}))
if __name__=="__main__":main()
