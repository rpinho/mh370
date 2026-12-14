from pathlib import Path
import hashlib,numpy as np,sys,os
from contextlib import chdir
source=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(source))
from raster import Raster
arr={};sha=[]
rng=np.random.default_rng(5152)
with chdir(source):
 for i in range(4):
  r=Raster(i,3)
  z=np.zeros((r.h,(r.w+7)//8),dtype='u1')
  for j in range(len(r.p[324])):
   k,l=divmod(j,r.cols)
   q=r.block(j)
   out=z[k*512:(k+1)*512,l*64:(l+1)*64]
   out[:]=np.packbits((q!=0)&(q!=256),axis=1)[:out.shape[0],:out.shape[1]]
  x,y=rng.uniform(86,93,4096),rng.uniform(-39,-36,4096)
  a,b=r.xy(x,y)
  vals=r.sample(x,y)
  inside=(a>=0)&(a<r.w)&(b>=0)&(b<r.h)
  assert np.array_equal((z[b[inside],a[inside]//8]>>(7-a[inside]%8))&1,((vals>0)&(vals!=256))[inside])
  arr['mask'+str(i)]=z;arr['ref'+str(i)]=[r.left,r.top,r.dx,r.dy,r.w,r.h]
  sha.append(hashlib.sha256(r.data).hexdigest()+'  '+str(i)+'.tif')
  print(i,r.w,r.h,flush=True)
np.savez_compressed('display.npz',**arr)
Path('raw_hashes.txt').write_text('\n'.join(sha)+'\n')
