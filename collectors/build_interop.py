"""Conservative source-label crosswalks; never claim verified identity from labels."""
import collections,hashlib,json,pathlib,re,unicodedata
from collectors.common import write_json
ROOT=pathlib.Path(__file__).resolve().parents[1]
def norm(v):
    return " ".join(re.findall(r"\w+",unicodedata.normalize("NFKC",v or "").casefold().replace("&"," and ")))
def state(v):
    n=norm(v)
    return {"andaman and nicobar":"andaman and nicobar islands","nct of delhi":"delhi","orissa":"odisha","keralam":"kerala","jammu kashmir":"jammu and kashmir"}.get(n,n)
def name(v):
    return " ".join(sorted(re.sub(r"^(?:(?:adv|shri|smt|dr|prof|kumari|thiru|shree|shrimati)\s+)+","",norm(v)).split()))
def seat(v):
    return norm(v)
def index(rows,key):
    d=collections.defaultdict(list)
    for r in rows:d[key(r)].append(r)
    return d
def build(data):
    read=lambda p:json.loads((data/p).read_text())
    people={r["id"]:r for r in read("people.json")}
    seats={r["id"]:r for r in read("constituencies.json")}
    parties={r["id"]:r for r in read("parties.json")}
    obs=read("membership-observations.json")
    profiles=read("member-profiles.json")
    geo=read("pincode-index.json")
    roster=[]
    for r in obs:
        p=people[r["person_id"]];s=seats.get(r["constituency_id"],{})
        roster.append(dict(person_id=p["id"],membership_id=r["id"],name=p["name"],house=r["house"],state=r["state"],constituency=s.get("name"),constituency_id=r["constituency_id"],party=parties[r["party_id"]]["label"],status=r["status"],observed_on=r["observed_on"],identifiers=p.get("identifiers",[])))
    sig=lambda r:(r["house"],state(r["state"]),seat(r.get("constituency")),name(r["name"]))
    ri=index(roster,sig);pi=index([p for p in profiles if p["source_status"].casefold()=="sitting"],sig)
    links=[];pending=[];by_person={}
    for p in profiles:
        k=sig(p);matches=ri.get(k,[])
        # Require unique matching name, state, constituency, current source status AND party code.
        if p["source_status"].casefold()=="sitting" and len(matches)==len(pi.get(k,[]))==1 and norm(matches[0]["party"]) in (norm(p["party_short"]),norm(p["party"])):
            r=matches[0]
            l=dict(namespace=p["namespace"],external_id=p["source_member_id"],person_id=r["person_id"],status="provisional_exact_multi_field",method="unique normalized name, state, seat, party and sitting status",source=p["source"])
            links.append(l);by_person[r["person_id"]]=p
        else:pending.append(dict(namespace=p["namespace"],external_id=p["source_member_id"],candidate_count=len(matches),status="unresolved"))
    ss=lambda r:(state(r["state"]),seat(r["name"]))
    si=index(list(seats.values()),ss);gi=index(list(geo["seats"].values()),ss)
    by_seat=index([r for r in roster if r["house"]=="LS"],lambda r:r["constituency_id"])
    seatlinks=[]
    for k,s in geo["seats"].items():
        matches=si.get(ss(s),[]);r=by_seat.get(matches[0]["id"],[]) if len(matches)==1 and len(gi[ss(s)])==1 else []
        seatlinks.append(dict(source_seat_key=k,boundary_id=s["boundary_id"],state=s["state"],name=s["name"],constituency_id=matches[0]["id"] if len(matches)==1 and len(gi[ss(s)])==1 else None,person_id=r[0]["person_id"] if len(r)==1 else None,status="provisional_exact_state_seat" if len(r)==1 else "unresolved"))
    for r in roster:
        p=by_person.get(r["person_id"])
        r["profile_source_id"]=p["source_member_id"] if p else None
        r["portrait_url"]=p["portrait_url"] if p else None
        r["profile_link_status"]="provisional_exact_multi_field" if p else "unresolved"
        r["official_directory"]="https://sansad.in/"+r["house"].lower()+"/members"
    quality=dict(roster=len(roster),profiles=len(profiles),profile_links=len(links),unresolved_profiles=len(pending),seat_versions=len(seatlinks),seat_person_links=sum(bool(r["person_id"]) for r in seatlinks),verified_links=0)
    write_json(data/"interop/person-crosswalk.json",links)
    write_json(data/"interop/unresolved-profiles.json",pending)
    write_json(data/"interop/seat-crosswalk.json",seatlinks)
    write_json(data/"interop/directory.json",roster)
    write_json(data/"interop/quality.json",quality)
    # Small prefix shards preserve ALL candidate seats and ambiguity; never filter by state.
    buckets=collections.defaultdict(dict)
    for pin,value in geo["pins"].items():buckets[pin[:2]][pin]=value
    for prefix,pins in sorted(buckets.items()):
        used={m["id"] for v in pins.values() for m in v["matches"]}
        write_json(data/"interop/pins"/(prefix+".json"),dict(boundary_edition_id=geo["boundary_edition_id"],pins=pins,seats={k:geo["seats"][k] for k in sorted(used)},independently_verified=False))
    print(quality)
if __name__=="__main__":build(ROOT/"data")
