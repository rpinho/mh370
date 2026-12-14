from pathlib import Path
import datetime as dt,json,hashlib,concurrent.futures as cf,requests,time
raw=Path('../raw')
def inventory():
 for y in range(2003,2025):
  for j in (65,73,81,89,97):
   d=dt.date(y,1,1)+dt.timedelta(days=j-1);end=d+dt.timedelta(days=7)
   for band,fam in [('chlor_a','CHL')]+([('Rrs_412','RRS'),('Rrs_555','RRS'),('bbp_443','IOP'),('pic','PIC')]if j==81 else []):
    p=f'AQUA_MODIS.{d:%Y%m%d}_{end:%Y%m%d}.L3m.8D.{fam}.{band}.4km.nc'
    u=f'https://oceandata.sci.gsfc.nasa.gov/opendap/MODISA/L3SMI/{d:%Y/%m%d}/'+p
    yield f'{y}{j:03}_{band}',band,u
def fetch(x):
 name,url=x
 fp=raw/name
 if fp.exists():return
 for k in range(3):
  try:
   r=requests.get(url,timeout=45)
   if r.ok and not r.content.lstrip().startswith((b'<',b'Error')):
    fp.write_bytes(r.content)
    (raw/(name+'.json')).write_text(json.dumps(dict(url=url,sha256=hashlib.sha256(r.content).hexdigest(),code=r.status_code,bytes=len(r.content))))
    print(name,len(r.content),flush=True)
    return
   print('issue',name,r.status_code,r.content[:150],flush=True)
  except Exception as e:print(name,type(e).__name__,flush=True)
  time.sleep(2)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(4) as ex:list(ex.map(fetch,[(n+s,u+s+('?' + b + '%5B3048:3095%5D%5B6456:6575%5D' if s=='.dods' else '')) for n,b,u in inventory() for s in ('.das','.dods')]))
