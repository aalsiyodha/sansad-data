"""Undocumented first-party roster endpoints; fail closed on schema or coverage drift."""
import argparse, datetime, json, pathlib, time, urllib.parse
try:
    from .common import fetch, state, canonical as canon, write_json, factual_rows, coverage
except ImportError:
    from common import fetch, state, canonical as canon, write_json, factual_rows, coverage
try: from .legislatures import roster_limits, active_term
except ImportError: from legislatures import roster_limits, active_term
ROOT=pathlib.Path(__file__).resolve().parents[1]
ENDPOINTS={'LS':('https://sansad.in/api_ls/member',{'loksabha':18,'sitting':1}),'RS':('https://sansad.in/api_rs/member/sitting-members',{'mpFlag':1})}
def val(row,*keys):
    for key in keys:
        v=row.get(key)
        if isinstance(v,(str,int)) and str(v).strip(): return str(v).strip()
    return ''
def shape(obj):
    if isinstance(obj,list): return obj,None
    if not isinstance(obj,dict): raise ValueError('Unexpected response type')
    for k in ['membersDtoList','content','data','members','memberList','result','records']:
        if isinstance(obj.get(k),list): return obj[k],obj.get('totalElements',obj.get('totalRecords',obj.get('_metadata',{}).get('totalElements',obj.get('metaDatasDto',{}).get('totalElements'))))
        if isinstance(obj.get(k),dict):
            try: return shape(obj[k])
            except ValueError: pass
    raise ValueError('Unknown roster response envelope')
def retrieve(house, loader=fetch):
    base,params=ENDPOINTS[house]; params=dict(params)
    if house=='LS': params['loksabha']=active_term(house)['number']
    result=[]; seen=set(); size=100
    first=None; expected=None; repeated_first=False
    for page in range(max(16, (roster_limits()[house][1]+size-1)//size+3)):
        url=base+'?'+urllib.parse.urlencode(dict(params,page=page,size=size))
        rows,total=shape(json.loads(loader(url)))
        if total is not None:
            total=int(total)
            if expected is not None and expected!=total: raise ValueError('Total changed during collection')
            expected=total
        if not rows:
            if page==0 and expected!=0: continue
            break
        items=[project(r,house,url) for r in rows]
        ids={r['official_id'] for r in items}
        if len(ids)!=len(items): raise ValueError('Duplicate IDs within page')
        if page==1 and ids==first and not repeated_first:
            repeated_first=True
            continue
        if seen.intersection(ids): raise ValueError('Overlapping or repeated API pages')
        if first is None: first=ids
        seen.update(ids); result.extend(items)
        if expected is not None and len(result)>=expected: break
        if expected is None and len(rows)>size:
            low,high=roster_limits()[house]
            if low<=len(result)<=high: break
            raise ValueError('Oversized response without credible house coverage')
        if expected is None and len(rows)<size: break
        if loader is fetch: time.sleep(1)
    else: raise ValueError('Pagination cap reached')
    if expected is not None and len(result)!=expected: raise ValueError('Total mismatch')
    low,high=roster_limits()[house]
    if not low<=len(result)<=high: raise ValueError('Unexpected house coverage: '+house)
    return result
def project(r,house,url):
    member=val(r,'mpsno','mpSno')
    name=' '.join(x for x in [val(r,'firstName'),val(r,'lastName')] if x)
    name=name or val(r,'mpFirstLastName','memberName','mpName','name')
    st=state(val(r,'stateName','state','stateSname'))
    party=val(r,'partySname','partyCode','partyName','party')
    seat=val(r,'constName','constituencyName','constituency','constituencySname','pcName')
    if not member or not name or not st or not party or (house=='LS' and not seat): raise ValueError('Required official field missing: '+house)
    category='nominated' if canon(st)=='nominated' else 'reported_member'
    return dict(name=name,state=st,party=party,house=house,constituency=seat if house=='LS' else '',source='https://sansad.in/'+house.lower()+'/members',retrieved_url=url,official_id=member,official_namespace='digital-sansad-'+house.lower()+'-mpsno',member_category=category,reported_notification_date=val(r,'notificationDate'),reported_expiration_date=val(r,'expirationDate'),emails=[])
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',type=pathlib.Path,default=ROOT/'data/raw/digital-sansad.json')
    args=parser.parse_args()
    rows=retrieve('LS')+retrieve('RS'); coverage(rows)
    rows.sort(key=lambda r:(r['house'],r['official_id']))
    path=args.output
    previous=json.loads(path.read_text()) if path.exists() else {}
    if factual_rows(previous.get('members',[]))==factual_rows(rows): return
    write_json(path,dict(complete=False,updated=datetime.date.today().isoformat(),source='Digital Sansad official roster endpoints; source-reported membership',members=rows))
if __name__=='__main__': main()
