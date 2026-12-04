"""Build approximate postal-to-electoral lookup from local licensed polygon datasets."""
import argparse,json,re,csv,hashlib
from pathlib import Path
import geopandas as gpd
try:
    from .common import state as normalize_state
except ImportError:
    from common import state as normalize_state
def digest(path):
    with open(path,'rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def load(path,cols):
    g=gpd.read_parquet(path) if str(path).endswith(".parquet") else gpd.read_file(path)
    if g.crs is None: raise ValueError("Missing CRS")
    g=g[cols+["geometry"]].to_crs(6933)
    g.geometry=g.geometry.make_valid()
    return g[g.geometry.notna() & ~g.geometry.is_empty].copy()
def build(post,seats,pin,state,name,number,vintage="unspecified",expected_seats=543,min_pins=17000,edition_id=None):
    p=load(post,[pin]).rename(columns={pin:"pin"})
    p["pin"]=p.pin.astype(str).str.strip()
    p=p[p.pin.str.fullmatch(r"[1-9][0-9]{5}")].dissolve(by="pin").reset_index()
    s=load(seats,[state,name,number]).rename(columns={state:"state",name:"name",number:"number"})
    s=s[s.number.astype(str).str.fullmatch(r"[0-9]+(?:\\.0+)?")].copy()
    s=s[s.number.astype(float).astype(int).between(1,expected_seats)]
    s["state"]=s.state.astype(str).map(normalize_state)
    s["id"]=s.state.astype(str)+":"+s.number.astype(int).astype(str)
    s["boundary_id"]=(edition_id or vintage)+":"+s["id"]
    if s.id.nunique()!=expected_seats: raise ValueError(f"Expected {expected_seats} distinct seats")
    s=s.dissolve(by="id",aggfunc="first").reset_index()
    if len(p)<min_pins: raise ValueError("Insufficient postal coverage")
    areas=p.set_index("pin").geometry.area
    x=gpd.overlay(p,s,how="intersection",keep_geom_type=True)
    x["fraction"]=x.geometry.area/x.pin.map(areas)
    index={}
    for k,g in x.groupby("pin"):
        matches=[{"id":r.id,"fraction":round(float(r.fraction),6)} for r in g.sort_values("fraction",ascending=False).itertuples() if r.fraction>0]
        index[k]={"matches":matches,"coverage":round(sum(r["fraction"] for r in matches),6),"possible_sliver":any(r["fraction"]<.005 for r in matches),"ambiguous":len(matches)!=1 or not .98<=sum(r["fraction"] for r in matches)<=1.02}
    for k in p.pin: index.setdefault(k,{"matches":[],"coverage":0,"ambiguous":True})
    catalog={r.id:{"state":str(r.state),"name":str(r.name),"number":int(r.number),"boundary_id":r.boundary_id} for r in s.itertuples()}
    return {"boundary_edition_id":edition_id or vintage,"boundary_vintage":vintage,"method":"approximate equal-area polygon intersection; not voter eligibility","seats":catalog,"pins":index}
def main():
    a=argparse.ArgumentParser()
    for k in ["postal","electoral","pin","state","name","number","postal-source","electoral-source","postal-license","electoral-license"]: a.add_argument("--"+k,required=True)
    a.add_argument("--output",default="data/pincode-index.json")
    a.add_argument("--boundary-vintage",required=True)
    a.add_argument("--expected-seats",type=int,required=True)
    a.add_argument("--min-pins",type=int,default=1)
    v=a.parse_args()
    result=build(v.postal,v.electoral,v.pin,v.state,v.name,v.number,v.boundary_vintage,v.expected_seats,v.min_pins)
    result["sources"]=[{"url":v.postal_source,"license":v.postal_license,"sha256":digest(v.postal)},{"url":v.electoral_source,"license":v.electoral_license,"sha256":digest(v.electoral)}]
    out=Path(v.output);out.parent.mkdir(parents=True,exist_ok=True)
    tmp=out.with_suffix(".tmp");tmp.write_text(json.dumps(result,ensure_ascii=False,separators=(",",":")));tmp.replace(out)
    print(len(result["pins"]), "PINs; approximate, not independently validated")
if __name__=="__main__":main()
