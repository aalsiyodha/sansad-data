import csv
from collections import Counter
from pathlib import Path
with (Path(__file__).resolve().parents[1]/"data/members.csv").open(encoding="utf-8",newline="") as f:
    rows=list(csv.DictReader(f))
print(Counter(r["house"] for r in rows))
print(Counter((r["state"],r["party"]) for r in rows).most_common(10))
