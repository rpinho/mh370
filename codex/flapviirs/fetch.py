import requests,datetime as dt,threading,concurrent.futures as cf,json,hashlib,time,re
from pathlib import Path
raw=Path('../raw')
bands=('Kd_490','poc')
years=range(2012,2027)
days=range(1,114,8)
url='https://oceandata.sci.gsfc.nasa.gov/opendap/VIIRS/L3SMI/'
tls=threading.local()
def items():
 for kind in ['8D','DAY']:
  for y in (years if kind=='8D' else [2014]):
   for j in (days if kind=='8D' else range(1,121)):
    d=dt.date(y,1,1)+dt.timedelta(days=j-1)
    window=d.strftime('%Y%m%d')+('_'+(d+dt.timedelta(days=7)).strftime('%Y%m%d') if kind=='8D' else '')
    for b in bands:
     p=f"SNPP_VIIRS.{window}.L3m.{kind}.{'KD' if b=='Kd_490' else 'POC'}.{b}.4km.nc"
     yield f'{kind}_{y}{j:03}_{b}',b,url+f'{d:%Y/%m%d}/'+p
def one(v):
 n,b,u=v
 if not hasattr(tls,'session'):tls.session=requests.Session()
 for ext,q in [('das',''),('dods',f'?{b}[3047:1:3096][6455:1:6576]'),('ascii',f'?{b}[3048:1:3095][6456:1:6575]')]:
  p=raw/(n+'.'+ext);request_url=u+'.'+ext+q
  if p.exists():continue
  result=dict(url=request_url)
  for i in range(3):
   try:
    r=tls.session.get(request_url,timeout=35)
    result.update(code=r.status_code,size=len(r.content))
    if r.ok and r.content.startswith((b'Attributes',b'Dataset')):
     result.update(sha=hashlib.sha256(r.content).hexdigest());p.write_bytes(r.content);break
    if r.status_code==404:break
   except Exception as e:result.update(issue=str(e)[:160])
   time.sleep(2)
  (raw/(p.name+'.json')).write_text(json.dumps(result))
  if not p.exists():print('missing',p.name,result.get('code'),flush=True);return
 print(n,flush=True)
if __name__=='__main__':
 a=list(items());a.sort(key=lambda x:('2014' not in x[0],x[0].startswith('DAY')))
 with cf.ThreadPoolExecutor(5) as ex:list(ex.map(one,a))
