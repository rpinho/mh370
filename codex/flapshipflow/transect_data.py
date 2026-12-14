from pathlib import Path
import subprocess,concurrent.futures
def pairs():
 for m in [11,12]:
  stop=29 if m==11 else 30
  for v in 'uv':
   for k in ['0:1:0','8:1:9']:
    name=f'{v}{m}_{k[0]}'
    url=f'https://thredds.nci.org.au/thredds/dodsC/gb6/BRAN/BRAN2023/daily/ocean_{v}_2014_{m}.nc.dods?{v}[0:1:{stop}][{k}][479:1:599][459:1:579]'
    yield name,url
def get(pair):
 name,url=pair;p=Path('data')/name
 if p.exists():return
 q=p.with_suffix('.part')
 for _ in range(2):
  r=subprocess.run(['curl','-gfsSL','--max-time','75',url,'-o',str(q)])
  if not r.returncode and q.read_bytes().startswith(b'Dataset')and q.stat().st_size>1600000:
   q.replace(p);break
 print(name,p.stat().st_size if p.exists()else 'missing',flush=True)
if __name__=='__main__':
 Path('data').mkdir(exist_ok=True)
 with concurrent.futures.ThreadPoolExecutor(3)as e:list(e.map(get,pairs()))
