from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import urllib.parse,subprocess,hashlib
args=[('south','2015-04-01','2015-04-30',-37.5,88.),('north','2015-07-01','2015-07-31',-35.,92.5),('pauseS','2016-05-08','2016-06-16',-37.5,88.),('pauseN','2016-05-08','2016-06-16',-35.,92.5)]
def get(arg):
 n,a,b,y,x=arg
 u='https://erddap.aoml.noaa.gov/hdb/erddap/griddap/WaveWatch_'+a[:4]+'.csv?'
 s=f'[({a}T00:00:00Z):1:({b}T23:00:00Z)][({y}):1:({y+.5})][({x}):1:({x+.5})]'
 url=u+urllib.parse.quote('Thgt'+s+',Tdir'+s+',Tper'+s,safe='(),:')
 f=Path(n+'.csv')
 if not f.exists():
  subprocess.run(['curl','-LsSf','--retry','2','--max-time','150',url,'-o',str(f)+'.part'],check=True)
  Path(str(f)+'.part').rename(f)
 print(n,len(f.read_bytes()),f.read_text().splitlines()[:3],flush=True)
 return n+' '+url+' '+hashlib.sha256(f.read_bytes()).hexdigest()
if __name__=='__main__':
 with ThreadPoolExecutor(2)as e:
  Path('sources.txt').write_text('\n'.join(e.map(get,args))+'\n')
