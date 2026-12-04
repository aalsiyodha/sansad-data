"""Build a review artifact from source boundary polygons; never certify voter eligibility."""
import json,pathlib,hashlib,urllib.request,tempfile
import geopandas as gpd
from collectors.spatial_mapping import build
from collectors.common import write_json
from collectors.legislatures import boundary
ROOT=pathlib.Path(__file__).resolve().parents[1]
def download(entry,path):
    h=hashlib.sha256()
    req=urllib.request.Request(entry["url"],headers={"User-Agent":"SansadData/0.6"})
    with urllib.request.urlopen(req,timeout=180) as r,path.open("wb") as f:
        count=0
        for b in iter(lambda:r.read(1048576),b""):
            count+=len(b)
            if count>1_500_000_000:raise ValueError("Boundary asset too large")
            h.update(b);f.write(b)
    if entry["sha256"] and h.hexdigest()!=entry["sha256"]:raise ValueError("Source checksum mismatch")
    return dict(entry,sha256=h.hexdigest(),bytes=count)
def pick(g,choices):
    for c in choices:
        if c in g.columns:return c
    raise ValueError("No expected column; actual: "+str(list(g.columns)))
def main():
    edition=boundary("in-pc-2024-reference")
    config=json.loads((ROOT/"collectors/geo_sources.json").read_text())
    with tempfile.TemporaryDirectory() as d:
        p=pathlib.Path(d); sources={k:download(v,p/(k+".parquet")) for k,v in config.items()}
        post=gpd.read_parquet(p/"postal.parquet");seats=gpd.read_parquet(p/"electoral.parquet")
        print("Postal columns",list(post.columns),"Electoral columns",list(seats.columns))
        if "is_constituency" not in seats:raise ValueError("Missing seat filter")
        seats=seats[seats.is_constituency==True].copy()
        if len(seats)!=edition["expected_seats"]:raise ValueError("Unexpected territorial seat count")
        seats.to_parquet(p/"filtered.parquet")
        result=build(p/"postal.parquet",p/"filtered.parquet",pick(post,["Pincode","pincode","PIN_CODE"]),"state_ut_name","ls_seat_name","ls_seat_code",edition["vintage"],edition["expected_seats"],edition["minimum_postal_codes"],edition["id"])
        result["sources"]=sources;result["status"]="review_candidate";result["license"]="Derived geometry lookup: source-specific terms apply; electoral base CC BY-SA 2.5 India"
        result["quality"]={"pins":len(result["pins"]),"seats":len(result["seats"]),"unmatched":sum(not x["matches"] for x in result["pins"].values()),"ambiguous":sum(x["ambiguous"] for x in result["pins"].values())}
        write_json(ROOT/"review/pincode-index.json",result)
        if len(result["pins"])<edition["minimum_postal_codes"] or len(result["seats"])!=edition["expected_seats"] or result["quality"]["unmatched"]>edition["maximum_unmatched_pins"]:raise ValueError("Geography coverage guard")
        # Publish as approximate research geometry only, not a certified mapping.
        result["status"]="experimental_approximate"
        result["independently_verified"]=False
        result["quality"]["single_candidate_complete"]=sum(not x["ambiguous"] for x in result["pins"].values())
        write_json(ROOT/"data/pincode-index.json",result)
        write_json(ROOT/"data/geography"/edition["id"]/"pincode-index.json",result)
        print(result["quality"])
if __name__=="__main__":main()
