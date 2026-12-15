import math,hashlib,csv,subprocess
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
def points():
 data=list(csv.DictReader(open('mapped.csv')))
 assert len(data)==420
 pts=[(i,float(r['lon']),float(r['lat']))for i,r in enumerate(data)]
 return pts+[(420+7*j+i,86.7+(i+.5)/7,-38.4-(j+.5)/6)for i in range(7) for j in range(3)]
def xy(x,y,z=15):
 n=2**z
 return n*(x+180)/360,n*(1-math.asinh(math.tan(math.radians(y)))/math.pi)/2
def name(x,y,z=15):
 a,b=xy(x,y,z);return f'L{z}R{int(b)}C{int(a)}.png'
def grab(fn):
 f=Path('tiles')/fn
 url='https://mh370-tiles.ausseabed.gov.au/MH370_Phase2_5m_WGS84/'+fn
 if not f.exists():
  p=subprocess.run(['curl','-q','--retry','2','--max-time','35','--max-filesize','750000','-sSL',url,'-w','%{http_code}'],capture_output=True)
  if p.returncode:return (fn,'failed',p.returncode,url)
  b=p.stdout[:-3];code=p.stdout[-3:].decode()
  if code=='200':
   assert b.startswith(b'\x89PNG');f.write_bytes(b)
  else:
   if code in ('403','404'):f.with_suffix('.'+code).write_bytes(b)
   return (fn,code,hashlib.sha256(b).hexdigest(),url)
 return (fn,'200',hashlib.sha256(f.read_bytes()).hexdigest(),url)
if __name__=='__main__':
 Path('tiles').mkdir(exist_ok=True)
 names=sorted({name(x,y)for i,x,y in points()})
 print('objects',len(names),flush=True)
 with ThreadPoolExecutor(5)as pool,open('manifest.csv','w')as f:
  for r in pool.map(grab,names):
   csv.writer(f).writerow(r);f.flush();print(*r[:2],flush=True)
