import requests, datetime as dt, concurrent.futures as c
from pathlib import Path

def inputs(year,doy):
    start=dt.date(year,1,1)+dt.timedelta(days=doy-1)
    end=start+dt.timedelta(days=7)
    name=f'AQUA_MODIS.{start:%Y%m%d}_{end:%Y%m%d}.L3m.8D.POC.poc.4km.nc'
    root=f'https://oceandata.sci.gsfc.nasa.gov/opendap/MODISA/L3SMI/{year}/{start:%m%d}/{name}'
    return name,root,start,end
def tasks():
    for y in range(2003,2025):
        for d in (81,):
            yield y,d
def retrieve(pair):
    y,d=pair
    name,root,*_=inputs(y,d)
    result=[]
    for ext in ('das','dods?poc[2952:3191][5976:7055]','ascii?poc[2951:3192][5975:7056]'):
        path=Path(f'../raw/{y}{d:03}.{ext.split("?")[0]}')
        url=root+'.'+ext
        if not path.exists():
            resp=requests.get(url,timeout=40)
            resp.raise_for_status()
            assert name.encode() in resp.content[:2000],resp.content[:400]
            path.write_bytes(resp.content)
        result.append((str(path),url))
    print(y,d)
    return result
if __name__=='__main__':
    with c.ThreadPoolExecutor(3)as pool:
        out=list(pool.map(retrieve,tasks()))
    Path('requests.txt').write_text(''.join(f'{p} {url}\n' for k in out for p,url in k))
