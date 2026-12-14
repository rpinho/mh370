import csv,datetime as dt,calendar,subprocess,concurrent.futures
from pathlib import Path
def months():
 months=set()
 for a in csv.DictReader(open('starts.csv')):
  if a['island']=='M':
   for k in [-36,12]:
    s=dt.datetime.fromtimestamp((int(a['hour'])+k)*3600,dt.timezone.utc)
    months.add((s.year,s.month))
 for y,m in sorted(months):
  stop=calendar.monthrange(y,m)[1]-1
  for v in 'uv':
   version=2023 if y>=2010 else 2020
   yield f'{v}{y}{m:02}',f'https://thredds.nci.org.au/thredds/dodsC/gb6/BRAN/BRAN{version}/daily/ocean_{v}_{y}_{m:02}.nc.dods?{v}[0:1:{stop}][0:1:0][529:1:569][554:1:594]'
def full(name):
 return (Path('../../flapnative/validated') if name[1:]<'201507' else Path('../../flaparrival/validated'))/name
def retrieve(pair):
 name,url=pair
 p=Path('raw')/name
 if p.exists()or full(name).exists():return
 temp=p.with_suffix('.part')
 for _ in range(2):
  rv=subprocess.run(['curl','-gfsSL','--max-time','70',url,'-o',str(temp)])
  if not rv.returncode and temp.read_bytes().startswith(b'Dataset')and temp.stat().st_size>165000:
   temp.replace(p);break
 print(name,p.stat().st_size if p.exists()else 'missing',flush=True)
if __name__=='__main__':
 Path('raw').mkdir(exist_ok=True)
 print(list(k for k,v in months()))
 with concurrent.futures.ThreadPoolExecutor(4)as ex:list(ex.map(retrieve,months()))
