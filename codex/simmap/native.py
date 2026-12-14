from visual import *
from positive import *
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
p0=(93.20335,-34.56143)
def direct():
 rng=np.random.default_rng(20261213)
 u,v=g.fwd(*np.broadcast_arrays(*p0,rng.uniform(0,360,4096),rng.uniform(0,2000,4096)))[:2]
 XY=[]
 for k,(L,T,dx,dy,z) in enumerate(load()):
  bounds=(L,T,L+dx*z.shape[1],T-dy*z.shape[0])
  print(k,bounds,z.shape,(z>0).sum(),z.min(),z.max())
  assert L<93.17 and T>-34.53 and bounds[2]>93.24 and bounds[3]<-34.59
  i=np.floor((T-v)/dy).astype(int);j=np.floor((u-L)/dx).astype(int)
  assert np.all(z[i,j]==pixel(u,v)[:,k])
  nz=z>0
  i,j=np.where(nz&~binary_erosion(nz))
  X=L+(j+.5)*dx;Y=T-(i+.5)*dy
  m=((X-p0[0])*90000)**2+((Y-p0[1])*110000)**2<2500**2
  XY.append(np.stack([X[m],Y[m]],1))
 X,Y=np.concatenate(XY).T
 xy=np.stack([(X-p0[0])*91700,(Y-p0[1])*110931],1);tree=cKDTree(xy)
 def test(q,full=False):
  x,y=p0[0]+q[0]/91700,p0[1]+q[1]/110931
  if norm(q)>500:return norm(q)
  d,j=tree.query(q,k=200)
  D=g.inv(*np.broadcast_arrays(x,y,X[j],Y[j]))[2]
  if full:return x,y,min(D)
  return -min(D)
 z=differential_evolution(test,[(-500,500)]*2,seed=33,tol=1e-7,popsize=20)
 x,y,d=test(z.x,True)
 D=g.inv(*np.broadcast_arrays(x,y,X,Y))[2]
 assert d==min(D)
 print('native best nearby',x,y,d)
 for u,v in [p0,(x,y),(93.20243442184608,-34.56137377219288),(93.2042603031384,-34.56149091408292)]:
  ds=[]
  for z in XY:
   if not len(z):ds.append(None);continue
   ds.append(min(g.inv(*np.broadcast_arrays(u,v,*z.T))[2]))
  print('point',u,v,ds,pixel(u,v),closest(u,v))
 a=outlines('areas');o=outlines('oi_coverage')
 print('outlines',[(i,inside(t,x,y)) for i,t in enumerate(a) if inside(t,x,y)],[(i,inside(t,x,y))for i,t in enumerate(o)if inside(t,x,y)])
 t,theta,s,k,q,v=testbase()
 for ep in ['hermite','linear']:
  b,f=exact(x,y,q,v,ep)
  z=abs(margins(b)).max((-1,-2))
  for ordinary in [False,True]:
   h=freq(f,f,ordinary)
   best=np.argmin(np.maximum(z,h/25+1))
   j=best
   print('radio',ep,ordinary,sum((z<=1)&(h<=0)),'k t theta sign',k[j],t[j],theta[j],s[j],'links, margin',b[j],f[j],z[j],h[j])
if __name__=='__main__':direct()
