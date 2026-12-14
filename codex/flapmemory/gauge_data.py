from local_data import *
def gauges():
 for m in [1,2,3,4,8,9]:
  for v in 'uv':
   stop=calendar.monthrange(2014,m)[1]-1
   name=f'{v}2014{m:02}'
   yield name,f'https://thredds.nci.org.au/thredds/dodsC/gb6/BRAN/BRAN2023/daily/ocean_{v}_2014_{m:02}.nc.dods?{v}[0:1:{stop}][0:1:1][519:1:559][534:1:574]'
def get(job):
 name,url=job
 p=Path('gauge')/name
 if p.exists():return
 temp=p.with_suffix('.part')
 for _ in range(2):
  r=subprocess.run(['curl','-gfsSL','--max-time','85',url,'-o',str(temp)])
  if not r.returncode and temp.read_bytes().startswith(b'Dataset') and temp.stat().st_size>370000:
   temp.replace(p);break
 print(name,p.stat().st_size if p.exists()else 'missing',flush=True)
if __name__=='__main__':
 Path('gauge').mkdir(exist_ok=True)
 with concurrent.futures.ThreadPoolExecutor(2) as e:list(e.map(get,gauges()))
