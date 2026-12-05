"""Additive analytical projection. Source observations remain authoritative."""
import argparse
import json
from pathlib import Path
import duckdb

TABLES={"people":"people.json","memberships":"membership-observations.json","parties":"parties.json","constituencies":"constituencies.json","historical_memberships":"historical-memberships.json"}

def build(data,output):
    data=Path(data).resolve()
    output=Path(output).resolve()
    output.mkdir(parents=True,exist_ok=False)
    with duckdb.connect(":memory:") as db:
        for table,name in TABLES.items():
            path=data/name
            db.execute(f"CREATE TABLE {table} AS SELECT * FROM read_json_auto(?)",[str(path)])
            expected=len(json.loads(path.read_text(encoding="utf-8")))
            count=db.execute(f"SELECT count(*) FROM {table}").fetchone()[0]
            if expected!=count: raise ValueError("row count mismatch: "+table)
            db.execute(f"COPY {table} TO ? (FORMAT PARQUET, COMPRESSION ZSTD)",[str(output/(table+".parquet"))])
        if db.execute("SELECT count(*) FROM memberships m LEFT JOIN people p ON m.person_id=p.id WHERE p.id IS NULL").fetchone()[0]:
            raise ValueError("orphan membership")
        manifest={t:db.execute(f"SELECT count(*) FROM {t}").fetchone()[0] for t in TABLES}
    (output/"manifest.json").write_text(json.dumps({"status":"experimental_projection","counts":manifest},sort_keys=True)+"\n")
def main():
    p=argparse.ArgumentParser()
    p.add_argument("data",type=Path);p.add_argument("output",type=Path)
    a=p.parse_args();build(a.data,a.output)
if __name__=="__main__": main()
