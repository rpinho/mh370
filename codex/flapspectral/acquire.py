from pathlib import Path
import datetime,sys,requests,time,shutil
from concurrent.futures import ThreadPoolExecutor
years=range(2003,2025)
waves=[412,443,469,488,531,547,555,645,667,678]
def uri(y,b,k):
 a=datetime.date(y,1,1)+datetime.timedelta(days=80);z=a+datetime.timedelta(days=7)
 return f'https://oceandata.sci.gsfc.nasa.gov/opendap/MODISA/L3SMI/{y}/{a:%m%d}/AQUA_MODIS.{a:%Y%m%d}_{z:%Y%m%d}.L3m.8D.RRS.Rrs_{b}.4km.nc.{k}'+(f'?Rrs_{b}%5B3048:1:3095%5D%5B6456:1:6575%5D' if k=='dods'else'')
def fetch(pair):
 y,b=pair
 for k in ('das','dods'):
  name=f'{y}081_Rrs_{b}.{k}';dst=Path('raw')/name
  if dst.exists():continue
  src=Path('../../flapjoint/raw')/name
  if b in (412,555)and src.is_file()and '--network-only'not in sys.argv:
   shutil.copyfile(src,dst);continue
  if b in (412,555) and '--fallback'not in sys.argv and '--network-only'not in sys.argv:continue
  for j in range(4):
   try:
    r=requests.get(uri(y,b,k),timeout=(8,35));r.raise_for_status()
    assert f'Rrs_{b}'.encode()in r.content and (b'Data:\n'in r.content if k=='dods'else b'processing_version'in r.content)
    dst.write_bytes(r.content);break
   except Exception as e:print('failed',name,str(e)[:130],flush=True);time.sleep(2**j)
 print(y,b,flush=True)
if __name__=='__main__':
 with ThreadPoolExecutor(4) as pool:list(pool.map(fetch,[(y,b)for b in [443,469,488,531,547,645,667,678,412,555]for y in years]))
