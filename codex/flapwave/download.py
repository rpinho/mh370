from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import requests,datetime as dt,json,numpy as np,hashlib,numcodecs,time
url='https://storage.googleapis.com/gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3/'
base=Path('../raw');base.mkdir(exist_ok=True)
meta=json.load(open('zmeta.json'))['metadata']
def fetch(k,i):
 c=meta[k+'/.zarray']
 key=k+'/'+str(i)+'.0'*(len(c['shape'])-1)
 p=base/key.replace('/','_')
 for j in range(5):
  try:
   if not p.is_file():
    r=requests.get(url+key,timeout=55);r.raise_for_status();data=r.content
   else:data=p.read_bytes()
   a=np.frombuffer(numcodecs.get_codec(c['compressor']).decode(data),dtype=c['dtype']).reshape(c['chunks'])
   if not p.exists():p.write_bytes(data)
   return a,hashlib.sha256(data).hexdigest(),key
  except Exception as e:
   print('attempt',j,key,str(e)[:130],flush=True)
   if j==4:raise
   time.sleep(2**j)
def one(d):
 i=t0+d*24
 r=[]
 for c in 'uv':
  a,h,key=fetch(c+'_component_stokes_drift',i)
  b=a[0,344:553:2,120:489:2][::-1]
  assert np.isfinite(b).mean()>.6 and np.nanmax(abs(b))<5
  r.append((b.copy(),h,key))
 return d,r
t0=(dt.date(2014,3,8)-dt.date(1900,1,1)).days*24
if __name__=='__main__':
 lines=[]
 for k,v in [('longitude',np.arange(1440)/4),('latitude',90-np.arange(721)/4),('time',None)]:
  i=t0//67706 if k=='time'else 0
  a,h,key=fetch(k,i)
  if v is None:v=np.arange(i*67706,(i+1)*67706)
  assert np.array_equal(a,v);lines.append((h,key))
  if k=='time':assert t0+509*24<=max(v)
 arr=[]
 with ThreadPoolExecutor(5)as pool:
  for d,r in pool.map(one,range(510)):
   arr.append(np.stack([x[0]for x in r],-1));lines.extend([x[1:]for x in r])
   if d%10==0:print('day',d,flush=True)
 with open('raw.sha256','w')as f:
  for h,key in lines:print(h,key,file=f)
 a=np.stack(arr)
 print(a.shape,np.nanmin(a),np.nanmax(a))
 np.savez_compressed('wave.npz',uv=a)
