"""Undocumented first-party roster endpoints; fail closed on schema or coverage drift."""
import csv, datetime, json, pathlib, time, urllib.request, urllib.parse, unicodedata, re
ROOT=pathlib.Path(__file__).resolve().parents[1]
ENDPOINTS={'LS':('https://sansad.in/api_ls/member',{'loksabha':18,'sitting':1}),'RS':('https://sansad.in/api_rs/member/sitting-members',{'mpFlag':1})}
def val(row,*keys):
    for key in keys:
        v=row.get(key)
        if isinstance(v,(str,int)) and str(v).strip(): return str(v).strip()
    return ''
def canon(s): return ' '.join(unicodedata.normalize('NFKC',s).casefold().split())
def state(s):
    return {'nct of delhi':'Delhi','national capital territory of delhi':'Delhi','jammu & kashmir':'Jammu and Kashmir','orissa':'Odisha','keralam':'Kerala'}.get(canon(s),s)
def shape(obj):
    if isinstance(obj,list): return obj,None
    if not isinstance(obj,dict): raise ValueError('Unexpected response type')
    for k in ['content','data','members','memberList','result']:
        if isinstance(obj.get(k),list): return obj[k],obj.get('totalElements',obj.get('totalRecords'))
        if isinstance(obj.get(k),dict):
            try: return shape(obj[k])
            except ValueError: pass
    raise ValueError('Unknown roster response envelope')
def retrieve(house):
    base,params=ENDPOINTS[house]; result=[]; seen=set(); size=100
    for page in range(15):
        url=base+'?'+urllib.parse.urlencode(dict(params,page=page,size=size))
        req=urllib.request.Request(url,headers={'Accept':'application/json','User-Agent':'SansadData/0.4 (weekly public roster; github.com/aalsiyodha/sansad-data)'})
        with urllib.request.urlopen(req,timeout=45) as res:
            raw=res.read(8_000_001)
        if len(raw)>8_000_000: raise ValueError('oversize response')
        rows,total=shape(json.loads(raw))
        if not rows: break
        for r in rows:
            item=project(r,house,url)
            if item['official_id'] in seen: raise ValueError('Repeated member or pagination ignored')
            seen.add(item['official_id']); result.append(item)
        if total is not None and len(result)>=int(total):
            if len(result)!=int(total): raise ValueError('Total mismatch')
            break
        if len(rows)<size: break
        time.sleep(1)
    else: raise ValueError('Pagination cap reached')
    return result
def project(r,house,url):
    member=val(r,'mpsno','mpSno')
    name=' '.join(x for x in [val(r,'firstName'),val(r,'lastName')] if x)
    name=name or val(r,'memberName','mpName','name')
    st=state(val(r,'stateName','state','stateSname'))
    party=val(r,'partySname','partyCode','partyName','party')
    seat=val(r,'constituencyName','constituency','constituencySname','pcName')
    if not member or not name or not st or not party or (house=='LS' and not seat): raise ValueError('Required official field missing: '+house)
    category='nominated' if canon(st)=='nominated' else 'reported_member'
    return dict(name=name,state=st,party=party,house=house,constituency=seat if house=='LS' else '',source='https://sansad.in/'+house.lower()+'/members',retrieved_url=url,official_id=member,official_namespace='digital-sansad-'+house.lower()+'-mpsno',member_category=category,reported_notification_date=val(r,'notificationDate'),reported_expiration_date=val(r,'expirationDate'),emails=[])
def main():
    rows=retrieve('LS')+retrieve('RS')
    counts={h:sum(r['house']==h for r in rows) for h in ENDPOINTS}
    if not 480<=counts['LS']<=543 or not 210<=counts['RS']<=245: raise ValueError('Unexpected coverage '+str(counts))
    rows.sort(key=lambda r:(r['house'],r['official_id']))
    data=ROOT/'data'; path=data/'members.json'
    previous=json.loads(path.read_text()) if path.exists() else {}
    if previous.get('members')==rows: return
    payload=dict(complete=False,updated=datetime.date.today().isoformat(),source='Digital Sansad official roster endpoints; source-reported membership',members=rows)
    path.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+'\n')
    with (data/'members.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['name','house','state','constituency','party','source','official_namespace','official_id','member_category'],extrasaction='ignore');w.writeheader();w.writerows(rows)
if __name__=='__main__': main()
