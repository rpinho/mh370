from pathlib import Path
import hashlib,datetime as dt,subprocess,json,csv
from concurrent.futures import ThreadPoolExecutor
raw=Path('../raw');raw.mkdir(exist_ok=True)
def fetch(url,name,bounds=None):
 p=raw/name
 if not p.exists():
  cmd=['curl','-fsSL','--max-time','45','--retry','2',url,'-o',str(p)+'.tmp']
  if bounds:cmd+=['-r',bounds]
  subprocess.run(cmd,check=True)
  Path(str(p)+'.tmp').rename(p)
 b=p.read_bytes()
 return b,[url,name,bounds or '',len(b),hashlib.sha256(b).hexdigest()]
def download(h):
 t=dt.datetime(2026,12,6)+dt.timedelta(hours=h); step=h%6 if h<=183 else 6
 b=t-dt.timedelta(hours=step)
 u=f'https://noaa-gfs-bdp-pds.s3.amazonaws.com/gfs.{b:%Y%m%d}/{b:%H}/wave/gridded/gfswave.t{b:%H}z.global.0p25.f{step:03d}.grib2'
 idx,record=fetch(u+'.idx',str(h)+'.idx')
 lines=idx.decode().splitlines()
 x,=[i for i,line in enumerate(lines)if ':HTSGW:' in line]
 assert ':PERPW:'in lines[x+1]
 l=int(lines[x].split(':')[1]);r=int(lines[x+2].split(':')[1])
 a,q=fetch(u,str(h)+'.wave',f'{l}-{r-1}')
 assert len(a)==r-l and a[:4]==b'GRIB' and a[-4:]==b'7777'
 print(h,len(a),flush=True);return [record,q]
def other():
 points=[(x/2,y/2)for x in range(181,188)for y in range(-72,-67)]
 out=[]
 for i in range(0,len(points),10):
  p=points[i:i+10]
  lat=','.join(str(y)for x,y in p);lon=','.join(str(x)for x,y in p)
  url=f'https://marine-api.open-meteo.com/v1/marine?latitude={lat}&longitude={lon}&start_date=2026-12-06&end_date=2026-12-13&hourly=wave_height,wave_period,wave_peak_period&models=ecmwf_wam025&cell_selection=nearest'
  s,r=fetch(url,f'ecmwf{i}.json')
  rows=json.loads(s)
  assert len(rows)==len(p)
  for row,(x,y)in zip(rows,p):
   assert abs(row['longitude']-x)<.01 and abs(row['latitude']-y)<.01
  out.append(r)
 return out
if __name__=='__main__':
 with ThreadPoolExecutor(5)as pool:
  m=pool.submit(other)
  data=list(pool.map(download,range(0,187,3)))
  with open('sources.csv','w')as f:
   w=csv.writer(f);w.writerow('url file range bytes sha256'.split());w.writerows(sum(data,[])+m.result())
