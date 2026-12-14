from pathlib import Path
import concurrent.futures,datetime as dt,hashlib,csv,subprocess,time
src=Path('../../flapcarbon/raw');root=Path('../history');root.mkdir(exist_ok=True)
def job(i):
 yr,day=i
 s=dt.date(yr,1,1)+dt.timedelta(days=day-1);t=min(s+dt.timedelta(days=7),dt.date(yr,12,31))
 url=f'https://oceandata.sci.gsfc.nasa.gov/opendap/MODISA/L3SMI/{yr}/{s:%m%d}/AQUA_MODIS.{s:%Y%m%d}_{t:%Y%m%d}.L3m.8D.POC.poc.4km.nc.dods?poc%5B3048:3095%5D%5B6456:6575%5D'
 name=f'{yr}{day:03}.dods'
 f=(src if day in (65,73,81,89,97)else root)/name
 for j in range(3):
  if not f.exists():
   assert f.parent==root
   p=f.with_suffix('.part')
   r=subprocess.run(['curl','-fgsSL','--max-time','35',url,'-o',str(p)])
   if r.returncode or not p.read_bytes().startswith(b'Dataset')or p.stat().st_size<23760:time.sleep(3);continue
   p.replace(f)
  b=f.read_bytes()
  assert f'{s:%Y%m%d}_{t:%Y%m%d}'.encode()in b[:240]and len(b.split(b'Data:\n',1)[1])==23736
  print(name,len(b),flush=True);return (yr,day,str(f),hashlib.sha256(b).hexdigest(),url)
 print('unavailable',url,flush=True);return (yr,day,str(f),'',url)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(3)as pool:
  records=list(pool.map(job,[(y,i)for y in (2013,2014) for i in range(105,362,8)]))
 with open('late.csv','w')as f:
  w=csv.writer(f,lineterminator='\n');w.writerow('year doy file sha256 url'.split());w.writerows(records)
