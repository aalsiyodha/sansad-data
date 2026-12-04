"""Promote only the primary source in a disposable validation workspace."""
import argparse,json,pathlib
try:
    from .common import coverage,write_json,write_csv,factual_rows
except ImportError:
    from common import coverage,write_json,write_csv,factual_rows
ROOT=pathlib.Path(__file__).resolve().parents[1]
def main():
    p=argparse.ArgumentParser();p.add_argument('--data',type=pathlib.Path,default=ROOT/'data');a=p.parse_args()
    incoming=json.loads((a.data/'raw/digital-sansad.json').read_text())
    old=json.loads((a.data/'members.json').read_text())
    coverage(incoming['members'])
    if not all(r.get('official_id') and r.get('official_namespace') for r in incoming['members']): raise ValueError('Primary source IDs required')
    if factual_rows(old['members'])==factual_rows(incoming['members']): return
    write_json(a.data/'members.json',incoming)
    write_csv(a.data/'members.csv',incoming['members'],['name','house','state','constituency','party','source','official_namespace','official_id','member_category'])
if __name__=='__main__': main()
