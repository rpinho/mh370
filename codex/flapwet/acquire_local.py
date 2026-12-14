import datetime as dt,csv,calendar,subprocess,concurrent.futures
from pathlib import Path
def pairs():
 months=set()
 for r in csv.DictReader(open('historical.csv')):
  if r['dry']=='1':
   for k in [-12,12]:
    d=dt.datetime.fromtimestamp((int(r['hour'])+k)*3600,dt.timezone.utc)
    months.add((d.year,d.month))
 for y,m in sorted(months):
  for v in 'uv':
   stop=calendar.monthrange(y,m)[1]-1
   name=f'{v}{y}{m:02}'
   url=f'https://thredds.nci.org.au/thredds/dodsC/gb6/BRAN/BRAN2023/daily/ocean_{v}_{y}_{m:02}.nc.dods?{v}[0:1:{stop}][0:1:0][519:1:559][534:1:574]'
   yield name,url if y>=2010 else url.replace("BRAN2023","BRAN2020")
def get(job):
 name,url=job;p=Path('subset')/name
 if p.exists():return
 if name[1:]=='201409':return
 t=p.with_suffix('.part')
 r=subprocess.run(['curl','-gfsSL','--max-time','55',url,'-o',str(t)])
 if r.returncode==0 and t.read_bytes().startswith(b'Dataset') and t.stat().st_size>160000:t.replace(p)
 print(name,r.returncode,p.stat().st_size if p.exists()else 'missing',flush=True)
if __name__=='__main__':
 Path('subset').mkdir(exist_ok=True)
 with concurrent.futures.ThreadPoolExecutor(3)as e:list(e.map(get,pairs()))
