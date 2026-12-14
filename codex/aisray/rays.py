import numpy as np,zlib
from pyproj import Transformer
from scipy.ndimage import map_coordinates
T=Transformer.from_crs(4326,32745,always_xy=True)
M=Transformer.from_crs(32745,3857,always_xy=True)
R=Transformer.from_crs(32745,4326,always_xy=True)
O=np.array(T.transform(87.82659136,-37.94004827))
A=np.deg2rad([55.5563,145.5563])
B=np.array([np.sin(A),np.cos(A)])
D=np.load('depth.npz')
X,Y,Z=D['X'],D['Y'],D['Z'].astype(float)
U=np.arange(-300,301,10)
V=np.arange(-1800,1801,5)
def coords(u,v):return O[:,None,None]+B[:,0,None,None]*u[:,None]+B[:,1,None,None]*v[None,:]
def gap():
 a=np.load('tiles.npz');lon,lat=R.transform(*coords(U,V))
 l,t,dx,dy,w,h=a['ref'][1]
 i,j=np.floor((t-lat)/dy).astype(int),np.floor((lon-l)/dx).astype(int)
 k=i//512*int(np.ceil(w/512))+j//512
 out=np.zeros_like(i)
 for num in np.unique(k):
  ix=k==num
  f=a[f't1_{num}'].tobytes()
  z=np.frombuffer(zlib.decompress(f[4:-4]),np.uint8).reshape(512,512)
  out[ix]=z[i[ix]%512,j[ix]%512]
 m=(out==0)
 assert m[:,360].all()
 # extent of contiguous run around center
 return np.array([(np.argmax(~m[:,360::s],axis=1)-.5)*5 for s in [-1,1]])
def sample(u):
 x,y=M.transform(*coords(u,V))
 return np.stack([(Y[0]-y)/150,(x-X[0])/150])
def seen(z,H,L,slant=True):
 d=np.arange(z.shape[-1])*5.
 dz=z-z[...,:1]-H
 phi=dz[...,1:]/d[1:]
 vis=phi>=np.maximum.accumulate(phi,axis=-1)-1e-12
 ok=d**2+dz**2<=L**2 if slant else np.broadcast_to(d<=L,z.shape)
 return ok[...,1:]&vis
def lab():
 rng=np.random.default_rng(8722);h=rng.uniform(50,150,(4096,1))
 d=np.arange(361)*5
 reach=lambda m:(360-m[:,::-1].argmax(1))*5
 for slope in [0,.05,-.05]:
  a=seen(slope*d[None,:]+np.zeros_like(h),h,1110)
  gold=(slope*h+np.sqrt((1+slope*slope)*1110**2-h*h))/(1+slope*slope)
  assert np.allclose(reach(a),np.floor(gold[:,0]/5)*5)
  assert np.all(reach(seen(np.zeros_like(h)*d,h,1000,False))==1000)
 z=np.zeros_like(h)*d;idx=rng.integers(10,75,4096)
 z[np.arange(4096),idx]=h[:,0]+10
 assert np.all(reach(seen(z,h,1110))==idx*5)
 assert np.sum(reach(seen(z,h,1110))==idx[rng.permutation(len(idx))]*5)<100
 q=rng.normal(size=(2,4096));xy=B@q
 assert np.max(abs(B.T@xy-q))<1e-10
 assert (np.linalg.norm(B.T@xy[:,::-1]-q,axis=0)<.01).sum()<8
 print('4096 each flat, tilted, raised obstacle, scrambled and coordinate checks')
def analyze(z,S=1700,H=100,L=1110,slant=True):
 n=S//5
 # positive and negative neighbor runs to center, then across to opposite side
 reaches=[];mask=np.zeros(z.shape,dtype=bool)
 for sign in [-1,1]:
  k=360+sign*n
  side=z[...,k::-1] if sign>0 else z[...,k:]
  s=seen(side,H,L,slant)
  j=np.argmax(s[...,::-1],axis=-1)
  reaches.append(S-5*(s.shape[-1]-j)-2.5)
  assert np.all(s.any(-1))
  for direction in [-1,1]:
   ray=z[...,k::direction];use=seen(ray,H,L,slant)
   mask[...,k::direction][...,1:]|=use
  mask[...,k]=True
 absent=~mask.copy()
 for sign in [-1,1]:
  ray=z[...,360::sign];mask[...,360::sign][...,1:]|=seen(ray,H,L,slant)
 mask[...,360]=True
 return np.stack(reaches),absent,~mask
def stats(a):return np.round([np.min(a),np.median(a),np.max(a)],2)
def run():
 lab();obs=gap()
 print('observed ends and width min med max',stats(obs[0]),stats(obs[1]),stats(obs.sum(0)))
 ij=sample(U);z=map_coordinates(Z,ij,order=1);assert np.isfinite(z).all()
 inside=(V>=-obs[0,:,None])&(V<=obs[1,:,None])
 q=np.diff(z,axis=1)
 print('cross slope extremes',stats(np.degrees(np.arctan(q/5))))
 for typ,a in [('real',z),('flat',z*0)]:
  for S in [1700,1600,1800]:
   for H in [100,50,150]:
    for L in [1110,1000]:
     edge,missing,intact=analyze(a,S,H,L,L==1110)
     score=lambda f:np.sum(inside&f)/np.sum(inside|f)
     print(typ,S,H,L,'width',stats(edge.sum(0)),'both abs med',np.round(np.median(abs(edge-obs),axis=1),1),'overlap',round(score(missing),4),'intact shadow fraction inside',round((inside&intact).sum()/inside.sum(),5))
     if typ=='real' and (S,H,L)==(1700,100,1110):
      np.savetxt('profile.csv',np.column_stack([U,obs.T,edge.T]),fmt='%.1f',delimiter=',',header='along,meas_left,meas_right,ray_left,ray_right',comments='')
 print('cross-section relief p5 p50 p95 m',np.round(np.percentile(np.ptp(z,axis=1),[5,50,95]),1))
if __name__=='__main__':run()
