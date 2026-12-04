"""Validate catalog schema, unique IDs and actual checked-out assets."""
import pathlib,json,hashlib
from jsonschema import Draft202012Validator
ROOT=pathlib.Path(__file__).resolve().parents[1]
def validate(root=ROOT):
    c=json.loads((root/"data/catalog.json").read_text())
    s=json.loads((root/"schemas/catalog.schema.json").read_text())
    Draft202012Validator(s).validate(c)
    ids=set()
    for e in c["datasets"]:
        if e["id"] in ids: raise ValueError("Duplicate dataset ID")
        ids.add(e["id"])
        p=(root/e["path"]).resolve()
        if not p.is_relative_to((root/"data").resolve()): raise ValueError("Unsafe path")
        if e["status"]!="published_snapshot": continue
        if not p.is_file() or p.stat().st_size!=e["bytes"]: raise ValueError("Missing/changed asset: "+e["path"])
        with p.open("rb") as f: digest=hashlib.file_digest(f,"sha256").hexdigest()
        if digest!=e["sha256"]: raise ValueError("Checksum mismatch: "+e["path"])
if __name__=="__main__": validate()
