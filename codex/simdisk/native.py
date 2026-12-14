from fields import *
from functools import lru_cache
import zlib,struct
from scipy.optimize import differential_evolution
from scipy.ndimage import binary_erosion
@lru_cache(maxsize=1)
def load():
 z=np.load('tiles.npz');R=[]
 for k,(L,T,dx,dy,w,h,cols,sz) in enumerate(z['ref']):
  keys=[q for q in z.files if q.startswith(f't{k}_')]
  I,J=zip(*[divmod(int(q.split('_')[1]),int(cols))for q in keys])
  i0=min(I);j0=min(J);ni=max(I)-i0+1;nj=max(J)-j0+1
  assert len(keys)==ni*nj
  patch=np.zeros((ni*512,nj*512),'u1')
  for key,i,j in zip(keys,I,J):
   data=z[key].tobytes();n=struct.unpack_from('<I',data)[0]
   assert n+8==len(data) and data[-8:-4]==data[-4:]
   block=np.frombuffer(zlib.decompress(data[4:-4]),dtype=('<u2'if sz==2 else 'u1')).reshape(512,512)
   if k in(2,3):block=((block>0)&(block!=256)).astype('u1')
   patch[(i-i0)*512:(i-i0+1)*512,(j-j0)*512:(j-j0+1)*512]=block
  R.append((L+j0*512*dx,T-i0*512*dy,dx,dy,patch))
 return R
def pixel(x,y,shift=0):
 vals=[]
 for L,T,dx,dy,z in load():
  i=np.floor((T-y)/dy+shift).astype(int);j=np.floor((x-L)/dx+shift).astype(int)
  inside=(0<=i)&(i<z.shape[0])&(0<=j)&(j<z.shape[1])
  a=z[i.clip(0,z.shape[0]-1),j.clip(0,z.shape[1]-1)]
  vals.append(np.where(inside,a,0))
 return np.stack(vals,axis=-1)
