"""Import pinned CC BY question metadata; preserve upstream rows and duplicate observations."""
import csv, hashlib, io, json, pathlib, tempfile, urllib.request, urllib.error, time, os, gzip, shutil
ROOT=pathlib.Path(__file__).resolve().parents[1]
DEST=ROOT/'data/external/knowmoreindia'
BULK=ROOT/'build'/'questions'
HEADER='lok_sabha,session,type,question_no,date,ministry,subject,members,pdf_url,pdf_url_hindi,doc_url,doc_url_hindi'.split(',')
def main():
    registry=json.loads((ROOT/'data/external/sources.json').read_text())
    source=registry['sources'][0]
    if source['repo']!='knowmoreindia/parliament-questions-data' or source['license']!='CC-BY-4.0': raise ValueError('Unexpected source or licence')
    results=[]
    with tempfile.TemporaryDirectory() as tmp:
        stage=pathlib.Path(tmp)
        for n,sha in source['question_blob_sha'].items():
            path=f'data/questions/ls{n}.csv'
            url='https://raw.githubusercontent.com/knowmoreindia/parliament-questions-data/main/'+path
            for attempt in range(3):
                try:
                    with urllib.request.urlopen(url,timeout=120) as response:
                        raw=response.read(100_000_001)
                    break
                except (OSError, urllib.error.URLError):
                    if attempt==2: raise
                    time.sleep(2**attempt)
            if len(raw)>100_000_000: raise ValueError('oversize source')
            blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
            if blob!=sha: raise ValueError(f'Upstream changed: {path}; review and repin')
            reader=csv.DictReader(io.StringIO(raw.decode('utf-8-sig'),newline=''))
            if reader.fieldnames!=HEADER: raise ValueError('schema mismatch')
            count=0; keys=set(); duplicates=0
            for row in reader:
                if None in row or any(v is None for v in row.values()) or row['lok_sabha']!=n or not row['question_no'] or not row['session']: raise ValueError('invalid row')
                key=tuple(row[k] for k in ('lok_sabha','session','type','question_no'))
                duplicates+=key in keys; keys.add(key); count+=1
            if count<10000: raise ValueError('unexpectedly incomplete source')
            name=f'ls{n}.csv'; (stage/name).write_bytes(raw)
            results.append(dict(file=name,rows=count,duplicate_keys=duplicates,source=url,git_blob_sha=sha,sha256=hashlib.sha256(raw).hexdigest()))
        BULK.mkdir(parents=True,exist_ok=True)
        import duckdb
        db=duckdb.connect(str(BULK/'questions.duckdb'))
        db.execute('CREATE OR REPLACE TABLE questions AS SELECT * FROM read_csv(?, all_varchar=true, header=true, union_by_name=true)', [[str(stage/r['file']) for r in results]])
        db.execute('CREATE OR REPLACE VIEW question_participants AS SELECT lok_sabha, session, type, question_no, trim(member) AS source_member_name, NULL::VARCHAR AS person_id FROM questions, unnest(string_split(members, \';\')) AS t(member) WHERE trim(member) <> \'\'')
        for table in ['questions','question_participants']:
            db.execute(f'COPY (SELECT * FROM {table}) TO ? (FORMAT PARQUET, COMPRESSION ZSTD)', [str(BULK/(table+'.parquet'))])
        db.close()
        for r in results:
            target=BULK/(r['file']+'.gz')
            with target.open('wb') as dest, (stage/r['file']).open('rb') as src:
                with gzip.GzipFile(filename='',mode='wb',fileobj=dest,mtime=0) as z: shutil.copyfileobj(src,z)
        (BULK/'LICENSE').write_bytes((DEST/'LICENSE').read_bytes())
        assets=[dict(file=p.name,bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in sorted(BULK.iterdir()) if p.is_file() and p.name!='manifest.json']
        manifest=dict(license='CC-BY-4.0',attribution=source['attribution'],files=results,assets=assets,total_rows=sum(r['rows'] for r in results),identity_links='unresolved; no automatic name joins',dedup_key=['lok_sabha','session','type','question_no'],duplicate_policy='preserved upstream observations')
        (BULK/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
if __name__=='__main__': main()
