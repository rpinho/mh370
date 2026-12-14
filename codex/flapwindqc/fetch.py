from pathlib import Path
import requests,concurrent.futures as cf
files={f'{k}wnd.10m.gauss.2014.nc':f'https://downloads.psl.noaa.gov/Datasets/ncep.reanalysis/surface_gauss/{k}wnd.10m.gauss.2014.nc' for k in 'uv'}
def get(pu):
 p,u=pu;f=Path('../raw')/p
 if f.exists():return
 with requests.get(u,timeout=60,stream=True) as r:
  print(p,r.status_code,r.headers.get('content-length'),flush=True)
  r.raise_for_status()
  fp=f.with_name(f.name+'.tmp')
  with open(fp,'wb')as h:
   for chunk in r.iter_content(2**20):h.write(chunk)
  fp.rename(f)
  print(f.stat().st_size,f.read_bytes()[:15],flush=True)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(2)as e:list(e.map(get,files.items()))
