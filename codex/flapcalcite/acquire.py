import datetime as dt,requests,concurrent.futures as cf
from pathlib import Path
raw=Path('../raw');years=range(2003,2024)
def info(y):
 day=dt.date(y,1,1)+dt.timedelta(days=80)
 name=f'AQUA_MODIS.{day:%Y%m%d}_{day+dt.timedelta(days=7):%Y%m%d}.L3m.8D.PIC.pic.4km.nc'
 return name,f'https://oceandata.sci.gsfc.nasa.gov/opendap/MODISA/L3SMI/{day:%Y/%m%d}/'+name+'.ascii?pic[3047:1:3096][6455:1:6576]'
def get(y):
 p=raw/f'{y}.ascii'
 if p.exists():return
 f,u=info(y);r=requests.get(u,timeout=40);r.raise_for_status()
 assert r.content.startswith(('Dataset: '+f).encode())
 p.write_bytes(r.content)
 print(y,len(r.content),flush=True)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(4) as ex:list(ex.map(get,years))
