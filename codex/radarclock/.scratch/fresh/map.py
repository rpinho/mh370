import numpy as np
from scipy.spatial import cKDTree
from scipy.optimize import least_squares
from pyproj import Geod
g=Geod(ellps="WGS84")
arr=np.load('points.npz');coast=arr['coast'];pix=arr['pix']
def feat(a,order):
 x,y=((a-[100,6])/5).T
 return np.array([np.ones_like(x),x,y,x*x,x*y,y*y,x*x*x,x*x*y,x*y*y,y*y*y][:order]).T
def fit(a=coast,order=6):
 tree=cKDTree(pix)
 A=feat(a,order)
 M=np.zeros((order,2));M[:3]=[[406,388],[362,0],[0,-360]]
 for t in [20,10,6,3]:
  for i in range(80):
   d,k=tree.query(A@M);w=(1+(d/t)**2)**-1
   nxt=np.linalg.lstsq(A*w[:,None],pix[k]*w[:,None],rcond=None)[0]
   if abs(M-nxt).max()<.001:break
   M=nxt
 return M
def inv(xy,M):
 return least_squares(lambda p:feat(p[None,:],len(M))[0]@M-xy,[99,6]).x
rng=np.random.default_rng(1045)
A=np.array([337.,421.]);B=np.array([144.,350.])
for order in [3,6,10]:
 M=fit(order=order)
 uv=feat(coast,order)@M
 print('terms',order,'coastline median and p90 residual px',np.round(np.percentile(cKDTree(pix).query(uv)[0],[50,90]),3))
 X,Y=inv(A,M),inv(B,M)
 assert np.max(np.abs(feat(np.array([X,Y]),order)@M-[A,B]))<.001
 print('endpoints and NM',np.round(X,4),np.round(Y,4),round(g.inv(*X,*Y)[2]/1852,3))
 n=4096
 def recover(point,m):
  # Vectorized numerical Newton using a local inverse.
  z=np.tile(point,(n,1))
  for _ in range(4):
   F=feat(z,order)@M
   a=(feat(z+[1e-6,0],order)@M-F)*1e6
   b=(feat(z+[0,1e-6],order)@M-F)*1e6
   z+=np.linalg.solve(np.stack([a,b],axis=2),(m-F)[:,:,None])[:,:,0]
  assert np.max(abs(feat(z,order)@M-m))<1e-6
  return z
 a,b=[recover(point,m+rng.uniform(-2,2,(n,2))) for point,m in [(X,A),(Y,B)]]
 dist=g.inv(*a.T,*b.T)[2]/1852
 print('sampled ±2 px NM',np.round([min(dist),max(dist)],3))
 assert np.max(abs(recover(X,feat(a,order)@M)-a))<1e-8
 assert not np.any(np.linalg.norm(recover(X,feat(a,order)@M)-np.roll(a,1,axis=0),axis=1)<1e-8)
