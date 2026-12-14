from pathlib import Path
import urllib.parse,concurrent.futures,subprocess,gzip,hashlib,re
root=Path('../raw');root.mkdir(exist_ok=True)
base='https://www.ncei.noaa.gov/data/international-comprehensive-ocean-atmosphere/v3/archive/final-untrim/IMMA1_R3.1.0_'
dates=['2014-10','2014-11','2014-12','2015-01']
def fetch(pair):
 date,a,b=pair
 url=base+date+'.gz'
 if date=='2015-01':url='https://www.ncei.noaa.gov/data/international-comprehensive-ocean-atmosphere/v3/archive/nrt/monthly/icoads-nrt_r3.0.2_final_d201501_c20220228.dat.gz'
 f=root/(date+'_'+str(a))
 if not f.exists() or f.stat().st_size!=b-a:
  subprocess.run(['curl','-fsSL','--max-time','90','--retry','3','--range',f'{a}-{b-1}','--max-filesize',str(b-a),url,'-D',str(f)+'.log','-o',f],check=True)
 assert f.stat().st_size==b-a
 meta=Path(str(f)+'.log').read_text().lower()
 assert f'content-range: bytes {a}-{b-1}/' in meta
 return int(re.search(r'content-range: bytes [\d-]+/(\d+)',meta)[1])
def download():
 step=4*1024**2
 with concurrent.futures.ThreadPoolExecutor(5)as pool:
  sizes=list(pool.map(fetch,[(d,0,step)for d in dates]))
  print(sizes,flush=True)
  pending=[(d,a,min(a+step,n))for d,n in zip(dates,sizes)for a in range(step,n,step)]
  for (d,a,b),n in zip(pending,pool.map(fetch,pending)):
   assert n==sizes[dates.index(d)]
   print(d,b,flush=True)
 for date,n in zip(dates,sizes):
  with open(root/(date+'.gz'),'wb')as f:
   for i in range(0,n,step):f.write((root/(date+'_'+str(i))).read_bytes())
if __name__=='__main__':
 import sys
 if '--2014'in sys.argv:dates=dates[:3]
 download()
