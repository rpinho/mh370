import requests,hashlib,json,sys
from pathlib import Path
from urllib.parse import urlparse
from concurrent.futures import ThreadPoolExecutor
root=Path('../raw')
def get(url):
 parsed=urlparse(url);assert parsed.scheme=='https'and parsed.hostname in ['data.laadsdaac.earthdatacloud.nasa.gov','ladsweb.modaps.eosdis.nasa.gov']
 f=root/Path(parsed.path).name
 if f.exists() and f.read_bytes()[:8]==b'\x89HDF\r\n\x1a\n':return
 auth=(Path.home()/'.config/earthdata/token').read_text().strip()
 try:
  with requests.get(url,headers={'Authorization':'Bearer '+auth},stream=True,timeout=120)as r:
   print(f.name,r.status_code,r.headers.get('Content-Type'),urlparse(r.url).hostname,flush=True)
   if r.status_code!=200:return
   p=f.with_suffix('.part')
   with p.open('wb')as out:
    for b in r.iter_content(131072):out.write(b)
   with p.open('rb') as h:
    if h.read(8)!=b'\x89HDF\r\n\x1a\n':return
   print(f.name,p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest(),flush=True)
   p.rename(f)
 except Exception as exc:print(f.name,type(exc).__name__,flush=True)
if __name__=='__main__':
 files=json.load(open('../../native1855/src/sources.json'))
 names=[orig.replace('MOD','IMG') for info in files.values() for orig,h in info]
 urls=['https://data.laadsdaac.earthdatacloud.nasa.gov/prod-lads/'+n.split('.')[0]+'/'+n for n in names]
 with ThreadPoolExecutor(3)as pool:list(pool.map(get,urls))
