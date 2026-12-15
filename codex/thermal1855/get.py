from concurrent.futures import ThreadPoolExecutor
from datetime import date,timedelta
from pathlib import Path
import hashlib,json,subprocess
base='https://gibs.earthdata.nasa.gov/'
raw=Path('../raw');raw.mkdir(exist_ok=True)
def fetch(z):
 fn,url=z;p=raw/fn
 if not p.exists():subprocess.run(['curl','--retry','3','--max-time','35','-fsS',url,'-o',str(p)],check=True)
 print(fn,p.stat().st_size,flush=True)
 return [fn,url,hashlib.sha256(p.read_bytes()).hexdigest()]
jobs=[]
for code,name,layer,path in [('i','VIIRS_Brightness_Temp_BandI5','Brightness_Temp_BandI5','250m/8/75/243'),('h','MODIS_VIIRS_Cloud_Top_Height','Cloud_Top_Height','1km/6/18/60')]:
 jobs.append((code+'.xml',base+'colormaps/v1.3/'+name+'.xml'))
 for k in range(-7,8):
  d=str(date(2014,3,7)+timedelta(k))
  jobs.append((code+d+'.png',base+'wmts/epsg4326/best/VIIRS_SNPP_'+layer+'_Night/default/'+d+'/'+path+'.png'))
with ThreadPoolExecutor(5) as p:r=list(p.map(fetch,jobs))
Path('index.json').write_text(json.dumps(r,indent=1))
