"""Build approximate postal-to-electoral lookup from local licensed polygon datasets."""
import argparse,json,re,csv,hashlib
from pathlib import Path
import geopandas as gpd
def load(path,cols):
    g=gpd.read_parquet(path) if str(path).endswith(".parquet") else gpd.read_file(path)
    if g.crs is None: raise ValueError("Missing CRS")
    g=g[cols+["geometry"]].to_crs(6933)
    g.geometry=g.geometry.make_valid()
    return g[g.geometry.notna() & ~g.geometry.is_empty].copy()
def build(post,seats,pin,state,name,number):
    p=load(post,[pin]).rename(columns={pin:"pin"})
    p["pin"]=p.pin.astype(str).str.strip()
    p=p[p.pin.str.fullmatch(r"[1-9][0-9]{5}")].dissolve(by="pin").reset_index()
    s=load(seats,[state,name,number]).rename(columns={state:"state",name:"name",number:"number"})
    s=s[s.number.astype(str).str.fullmatch(r"[0-9]+")].copy()
    s=s[s.number.astype(int).between(1,543)]
    s["id"]=s.state.astype(str)+":"+s.number.astype(int).astype(str)
    if s.id.nunique()!=543: raise ValueError("Expected 543 distinct seats")
    s=s.dissolve(by="id",aggfunc="first").reset_index()
    if len(p)<17000: raise ValueError("Insufficient postal coverage")
    areas=p.set_index("pin").geometry.area
    x=gpd.overlay(p,s,how="intersection",keep_geom_type=True)
    x["fraction"]=x.geometry.area/x.pin.map(areas)
    index={}
    for k,g in x.groupby("pin"):
        matches=[{"id":r.id,"fraction":round(float(r.fraction),6)} for r in g.sort_values("fraction",ascending=False).itertuples() if r.fraction>0]
        index[k]={"matches":matches,"coverage":round(sum(r["fraction"] for r in matches),6),"ambiguous":len(matches)!=1 or sum(r["fraction"] for r in matches)<.98}
    for k in p.pin: index.setdefault(k,{"matches":[],"coverage":0,"ambiguous":True})
    catalog={r.id:{"state":str(r.state),"name":str(r.name),"number":int(r.number)} for r in s.itertuples()}
    return {"method":"approximate equal-area polygon intersection; not voter eligibility","seats":catalog,"pins":index}
def main():
    a=argparse.ArgumentParser()
    for k in ["postal","electoral","pin","state","name","number","postal-source","electoral-source","postal-license","electoral-license"]: a.add_argument("--"+k,required=True)
    a.add_argument("--output",default="data/pincode-index.json")
    v=a.parse_args()
    result=build(v.postal,v.electoral,v.pin,v.state,v.name,v.number)
    result["sources"]=[{"url":v.postal_source,"license":v.postal_license,"sha256":hashlib.file_digest(open(v.postal,"rb"),"sha256").hexdigest()},{"url":v.electoral_source,"license":v.electoral_license,"sha256":hashlib.file_digest(open(v.electoral,"rb"),"sha256").hexdigest()}]
    out=Path(v.output);out.parent.mkdir(parents=True,exist_ok=True)
    tmp=out.with_suffix(".tmp");tmp.write_text(json.dumps(result,ensure_ascii=False,separators=(",",":")));tmp.replace(out)
    print(len(result["pins"]), "PINs; approximate, not independently validated")
if __name__=="__main__":main()
