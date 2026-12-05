"""Offline export integrity gate. Rights approvals are external maintainer decisions.

Both Git and release assets must be staged locally before verification.
This gate never downloads or publishes anything, and cannot establish legal rights.
"""
import argparse,csv,hashlib,json
from pathlib import Path,PurePosixPath
from jsonschema import Draft202012Validator

SCHEMA=Path(__file__).resolve().parents[1]/'schemas/export-manifest.schema.json'
def safe_path(root,relative):
    parts=relative.split('/')
    if any(p in ('','.','..') for p in parts):
        raise ValueError('unsafe path')
    root=Path(root).resolve()
    target=root
    for part in parts:
        target=target/part
        if target.is_symlink():raise ValueError('symlink rejected')
    if not target.is_file() or not target.resolve().is_relative_to(root):
        raise ValueError('missing or unsafe asset: '+relative)
    return target

def row_count(path,fmt):
    if fmt=='csv':
        with path.open(encoding='utf-8-sig',newline='') as f:
            reader=csv.reader(f,strict=True)
            header=next(reader,None)
            if not header or len(set(header))!=len(header):raise ValueError('invalid CSV header')
            count=0
            for row in reader:
                if len(row)!=len(header):raise ValueError('invalid CSV width')
                count+=1
            return count
    if fmt=='json':
        obj=json.loads(path.read_text(encoding='utf-8'))
        if not isinstance(obj,list):raise ValueError('export JSON must be row array')
        return len(obj)
    if fmt=='jsonl':
        with path.open(encoding='utf-8') as f:
            count=0
            for line in f:
                if not line.strip():raise ValueError('blank JSONL record')
                if not isinstance(json.loads(line),dict):raise ValueError('JSONL must contain objects')
                count+=1
            return count
    if fmt=='parquet':
        import duckdb
        with duckdb.connect() as con:
            return con.execute('SELECT count(*) FROM read_parquet(?)',[str(path)]).fetchone()[0]
    raise ValueError('unsupported format')

def validate(manifest,git_root,release_root,approved_rights):
    Draft202012Validator(json.loads(SCHEMA.read_text())).validate(manifest)
    ids=set()
    for src in manifest['sources']:
        if src['id'] in ids:raise ValueError('duplicate source')
        ids.add(src['id'])
        # Approval registry is separate from untrusted export manifest.
        approval=approved_rights.get(src['rights_decision'])
        if not approval or approval.get('source_id')!=src['id'] or approval.get('scope')!=src['scope'] or approval.get('source_sha256')!=src['sha256'] or approval.get('status')!='approved':
            raise ValueError('missing scope-specific rights approval: '+src['id'])
    seen=set()
    for art in manifest['artifacts']:
        key=art['distribution'],art['path']
        if key in seen:raise ValueError('duplicate artifact')
        seen.add(key)
        if not set(art['source_ids'])<=ids:raise ValueError('unknown source')
        path=safe_path(git_root if art['distribution']=='git' else release_root,art['path'])
        if path.stat().st_size!=art['bytes']:raise ValueError('size mismatch')
        with path.open('rb') as f:
            if hashlib.file_digest(f,'sha256').hexdigest()!=art['sha256']:raise ValueError('hash mismatch')
        if row_count(path,art['format'])!=art['rows']:raise ValueError('row count mismatch')
    return len(seen)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('manifest',type=Path);p.add_argument('--git-root',type=Path,required=True)
    p.add_argument('--release-root',type=Path,required=True);p.add_argument('--rights',type=Path,required=True)
    a=p.parse_args()
    print(json.dumps({'verified_assets':validate(json.loads(a.manifest.read_text()),a.git_root,a.release_root,json.loads(a.rights.read_text()))}))
if __name__=='__main__':main()
