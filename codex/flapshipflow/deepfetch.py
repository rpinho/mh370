from transect_data import *
def get(pair):
 name,url=pair;p=Path('data')/name
 if p.exists():return
 q=p.with_suffix('.part')
 for _ in range(2):
  r=subprocess.run(['curl','-gfsSL','--max-time','75',url,'-o',str(q)])
  if not r.returncode and q.read_bytes().startswith(b'Dataset')and q.stat().st_size>115000:
   q.replace(p);break
 print(name,p.stat().st_size if p.exists()else 'missing',flush=True)

def depths():
 for m,left,right in [(11,29,29),(12,0,3)]:
  for v in 'uv':
   for k in [26,31,38]:
    name=f'D{v}{m}_{k}'
    yield name,f'https://thredds.nci.org.au/thredds/dodsC/gb6/BRAN/BRAN2023/daily/ocean_{v}_2014_{m}.nc.dods?{v}[{left}:1:{right}][{k}:1:{k+1}][479:1:599][459:1:579]'
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(3)as e:list(e.map(get,depths()))
