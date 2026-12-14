import requests,re,hashlib
from pathlib import Path
from urllib.parse import urlparse
url=re.search('href="(https:[^"]*20140307T18540[^"]*L1A.nc)"',Path('oceandata.html').read_text())[1]
def read(u):
 x=urlparse(u)
 assert x.scheme=='https'and x.hostname=='oceandata.sci.gsfc.nasa.gov' and x.path.startswith('/getfile/')
 p=Path('../raw')/Path(x.path).name
 if not p.exists():
  with requests.get(u,headers={'Authorization':'Bearer '+(Path.home()/'.config/earthdata/token').read_text().strip()},stream=True,timeout=100,allow_redirects=False)as r:
   print(r.status_code,r.headers.get('Content-Type'),urlparse(r.headers.get('Location','')).hostname,flush=True)
   if r.status_code!=200:return
   with p.with_suffix('.part').open('wb') as f:
    for chunk in r.iter_content(2**20):f.write(chunk)
   with p.with_suffix('.part').open('rb')as f:assert f.read(8)==b'\x89HDF\r\n\x1a\n'
   p.with_suffix('.part').rename(p)
 print(p.name,p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest())
if __name__=='__main__':read(url)
