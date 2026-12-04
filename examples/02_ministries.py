import sys
import duckdb
with duckdb.connect() as db:
    print(db.execute("SELECT ministry,count(*) AS records FROM read_parquet(?) GROUP BY ministry ORDER BY records DESC LIMIT 10",[sys.argv[1]]).fetchall())
