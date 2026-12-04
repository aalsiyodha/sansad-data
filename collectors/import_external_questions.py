"""Import pinned CC BY question metadata; preserve upstream rows and duplicate observations."""
import csv, hashlib, io, json, pathlib, tempfile, urllib.request
ROOT=pathlib.Path(__file__).resolve().parents[1]
DEST=ROOT/'data/external/knowmoreindia'
HEADER='lok_sabha,session,type,question_no,date,ministry,subject,members,pdf_url,pdf_url_hindi,doc_url,doc_url_hindi'.split(',')
def main():
    registry=json.loads((ROOT/'data/external/sources.json').read_text())
    source=registry['sources'][0]
    assert source['repo']=='knowmoreindia/parliament-questions-data' and source['license']=='CC-BY-4.0'
    results=[]
    with tempfile.TemporaryDirectory() as tmp:
        stage=pathlib.Path(tmp)
        for n,sha in source['question_blob_sha'].items():
            path=f'data/questions/ls{n}.csv'
            url='https://raw.githubusercontent.com/knowmoreindia/parliament-questions-data/main/'+path
            with urllib.request.urlopen(url,timeout=120) as response:
                raw=response.read(100_000_001)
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
        output=DEST/'questions'; output.mkdir(parents=True,exist_ok=True)
        for r in results: (output/r['file']).write_bytes((stage/r['file']).read_bytes())
        (output/'manifest.json').write_text(json.dumps(dict(license='CC-BY-4.0',attribution=source['attribution'],files=results,total_rows=sum(r['rows'] for r in results)),indent=2)+'\n')
if __name__=='__main__': main()
