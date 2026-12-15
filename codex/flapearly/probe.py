import requests
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
base='https://oceandata.sci.gsfc.nasa.gov/opendap/MODISA/L3SMI/2014/0101/AQUA_MODIS.20140101_20140108.L3m.8D.POC.poc.4km.nc'
def fetch(pair):
 name,end=pair
 r=requests.get(base+end,timeout=45)
 print(name,r.status_code,len(r.content),r.content[:240],flush=True)
 if r.ok:Path(name).write_bytes(r.content)
if __name__=='__main__':
 with ThreadPoolExecutor(4) as pool:list(pool.map(fetch,[('metadata.das','.das'),('dimensions.dds','.dds'),('sample.dods','.dods?poc%5B3048:1:3095%5D%5B6456:1:6575%5D'),('axes.dods','.dods?lat%5B3000:1:3143%5D,lon%5B6336:1:6695%5D')]))
