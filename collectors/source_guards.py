"""Fail-closed staging guards; no publication side effects."""
import csv
import io
from pathlib import Path

def csv_rows(raw,required,allowed,previous_count=None,max_drop=0.05):
    if not 0<=max_drop<=1: raise ValueError("invalid drop threshold")
    text=raw.decode("utf-8-sig")
    if text.lstrip().startswith("<"): raise ValueError("HTML instead of CSV")
    reader=csv.DictReader(io.StringIO(text,newline=""),strict=True)
    fields=reader.fieldnames or []
    if len(set(fields))!=len(fields) or not set(required)<=set(fields) or not set(required)<=set(allowed):
        raise ValueError("unexpected source schema")
    rows=[]
    for row in reader:
        if None in row or any(v is None for v in row.values()): raise ValueError("malformed CSV row")
        rows.append({k:row[k] for k in allowed if k in row})
    if not rows: raise ValueError("empty source")
    if previous_count is not None and len(rows)<previous_count*(1-max_drop):
        raise ValueError("coverage regression")
    return rows

def assert_asset(path,root,max_bytes=10_000_000):
    path=Path(path);root=Path(root).resolve()
    if not path.resolve().is_relative_to(root) or path.is_symlink(): raise ValueError("unsafe asset")
    if path.stat().st_size>max_bytes: raise ValueError("bulk asset requires release storage")
