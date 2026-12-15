from pathlib import Path
import csv,hashlib,re,zlib,datetime,requests,time,sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
years=range(2003,2025);doys=range(1,58,8)
def dates(y,d):
 a=datetime.date(y,1,1)+datetime.timedelta(days=d-1)
 return a,a+datetime.timedelta(days=7)
def url(y,d,suffix):
 a,b=dates(y,d)
 p=f'https://oceandata.sci.gsfc.nasa.gov/opendap/MODISA/L3SMI/{y}/{a:%m%d}/AQUA_MODIS.{a:%Y%m%d}_{b:%Y%m%d}.L3m.8D.POC.poc.4km.nc'
 return p+('.das'if suffix=='das'else'.dods?poc%5B3000:1:3143%5D%5B6336:1:6695%5D')
def decode(buf,folder=(3000,3144,6336,6696)):
 h,raw=buf.split(b'Data:\n',1)
 y0,y1,x0,x1=folder
 nr=y1-y0;nc=x1-x0
 assert f'Int16 poc[lat = {nr}][lon = {nc}]'.encode()in h
 def parse(raw,n,dtype):
  counts=np.frombuffer(raw,'>i4',2)
  assert all(counts==n)
  return np.frombuffer(raw,dtype,n,8),raw[8+n*4:]
 val,raw=parse(raw,nr*nc,'>i4');lat,raw=parse(raw,nr,'>f4');lon,raw=parse(raw,nc,'>f4')
 assert len(raw)==0 and np.min(val)>=-32768 and np.max(val)<=32767
 assert np.max(abs(lat-(90-(np.arange(y0,y1)+.5)/24)))<3e-5
 assert np.max(abs(lon-(-180+(np.arange(x0,x1)+.5)/24)))<3e-5
 return val.reshape(nr,nc).astype(np.int16),lat,lon
def attrs(buf):
 text=buf.decode()
 return {k:v.strip('"')for k,v in re.findall(r'^\s*(?:String|Float32|Float64|Int16) (\w+) (.+?);$',text.split('    lat {',1)[0]+text.split('    NC_GLOBAL {',1)[1],re.M) if k in {'scale_factor','add_offset','units','valid_min','valid_max','_FillValue','product_name','processing_version','time_coverage_start','time_coverage_end'}}
def get(pair):
 y,d=pair
 for fmt in ('dods','das'):
  p=Path('raw')/f'{y}_{d:03d}.{fmt}'
  if p.exists():continue
  for n in range(4):
   try:
    r=requests.get(url(y,d,fmt),timeout=(8,35));r.raise_for_status()
    if fmt=='dods':decode(r.content)
    else:assert b'Attributes' in r.content and b'processing_version'in r.content
    p.write_bytes(r.content);break
   except Exception as e:
    print('retry',p,str(e)[:120],flush=True);time.sleep(2**n)
  if not p.exists():print('unresolved',p,flush=True)
 print('acquired',y,d,flush=True)
if __name__=='__main__':
 with ThreadPoolExecutor(4)as th:list(th.map(get,[(y,d) for d in doys for y in years]))
