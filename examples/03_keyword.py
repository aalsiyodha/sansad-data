import sys
import duckdb
with duckdb.connect() as db:
    print(db.execute("SELECT date,subject,pdf_url FROM read_parquet(?) WHERE contains(lower(subject),lower(?)) LIMIT 20",[sys.argv[1],sys.argv[2]]).fetchall())
