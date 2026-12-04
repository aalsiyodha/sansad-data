"""Publish normalized, provisional identity observations without guessing cross-house matches."""
import csv, json, pathlib, re, unicodedata, uuid, collections, hashlib, datetime
ROOT=pathlib.Path(__file__).resolve().parents[1]
NS=uuid.UUID("2144c8b4-3489-49f6-8f41-8b0ce1e2dcf2")
def canonical(s):
    return " ".join(unicodedata.normalize("NFKC",s).casefold().split())
def uid(kind,key): return kind+":"+str(uuid.uuid5(NS,kind+"|"+key))
def identity_key(row):
    if row.get("official_id"): return row["official_namespace"]+"|"+row["official_id"]
    return "|".join(canonical(row[k]) for k in ("house","state","name"))
def normalize(snapshot,registry):
    rows=snapshot["members"]
    stamp=snapshot["updated"]
    datetime.date.fromisoformat(stamp)
    counts=collections.Counter(r["house"] for r in rows)
    if set(counts)!={"LS","RS"} or not 480<=counts["LS"]<=543 or not 210<=counts["RS"]<=245: raise ValueError("Unexpected house coverage")
    keys=[identity_key(r) for r in rows]
    if len(set(keys))!=len(keys): raise ValueError("Duplicate source identities")
    people={}; parties={}; observations=[]; seats={}
    for row,key in zip(rows,keys):
        if any(not isinstance(row[k],str) or not row[k].strip() for k in ("name","state","party","house")): raise ValueError("Missing required field")
        if key not in registry: registry[key]=uid("person",key) if row.get("official_id") else uid("person", "provisional|"+key)
        person=registry[key]
        if person in people: raise ValueError("Conflicting simultaneous identity assignments")
        party=uid("party-label",canonical(row["party"]))
        parties[party]={"id":party,"label":row["party"],"status":"source_label_unresolved"}
        seat=None
        if row["house"]=="LS" and row.get("constituency"):
            seat=uid("seat-label",canonical(row["state"])+"|"+canonical(row["constituency"]))
            if seat in seats: raise ValueError("Multiple observed representatives for one seat")
            seats[seat]={"id":seat,"name":row["constituency"],"state":row["state"],"status":"provisional_not_eci_id"}
        provenance={"source":snapshot["source"],"imported_on":stamp,"official_directory":row["source"],"retrieved_url":row.get("retrieved_url"),"verification_url":row["source"],"reported_notification_date":row.get("reported_notification_date"),"reported_expiration_date":row.get("reported_expiration_date"),"member_category":row.get("member_category")}
        people[person]={"id":person,"name":row["name"],"identity_status":"provisional","identifiers":[{"scheme":row["official_namespace"],"identifier":row["official_id"]}] if row.get("official_id") else [],"provenance":provenance}
        observations.append({"id":uid("observation",person+"|"+stamp),"person_id":person,"party_id":party,"constituency_id":seat,"house":row["house"],"state":row["state"],"observed_on":stamp,"term_start":None,"term_end":None,"status":"reported_current_unverified","provenance":provenance})
    quality={"imported_on":stamp,"records":len(rows),"by_house":dict(counts),"provisional_person_ids":len(people),"official_person_ids_verified":0,"official_ids_source_reported":sum(bool(r.get("official_id")) for r in rows),"source":snapshot["source"],"missing_ls_constituency":sum(r["house"]=="LS" and not r.get("constituency") for r in rows),"membership_independently_verified":False,"identity_crosswalk_complete":False,"geography_complete":False,"notes":["Observation date is not term start.","Names are not globally unique; no automated cross-house merges.","Party and seat label IDs are not official identifiers."]}
    return {"people":list(people.values()),"parties":list(parties.values()),"constituencies":list(seats.values()),"membership-observations":observations,"quality":quality,"identity-registry":registry}
def write(path,obj):
    tmp=path.with_suffix(path.suffix+".tmp")
    tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=2,sort_keys=True)+"\n",encoding="utf-8");tmp.replace(path)
def main():
    import argparse
    parser=argparse.ArgumentParser(); parser.add_argument("--data",type=pathlib.Path,default=ROOT/"data"); args=parser.parse_args()
    data=args.data; snapshot=json.loads((data/"members.json").read_text(encoding="utf-8"))
    reg=data/"identity-registry.json"
    registry=json.loads(reg.read_text()) if reg.exists() else {}
    tables=normalize(snapshot,registry)
    history=data/"history"; history.mkdir(exist_ok=True)
    digest=hashlib.sha256(json.dumps(snapshot,sort_keys=True,ensure_ascii=False).encode()).hexdigest()[:16]
    historical=history/(snapshot["updated"]+"-"+digest+".json")
    if not historical.exists(): write(historical,tables["membership-observations"])
    for name,table in tables.items(): write(data/(name+".json"),table)
    for name in ("people","parties","constituencies","membership-observations"):
        path=data/(name+".jsonl");path.write_text("".join(json.dumps(r,ensure_ascii=False,sort_keys=True)+"\n" for r in tables[name]),encoding="utf-8")
    print(json.dumps(tables["quality"],indent=2))
if __name__=="__main__": main()
