import numpy as np
from scipy.ndimage import gaussian_filter,binary_erosion
from scipy.spatial import cKDTree
def delta(a,b):return (a-b+90)%180-90
def vector(x,y):
 # North through east to tangent, given gradient east and north components.
 return (x-1j*y)**2/np.maximum(x*x+y*y,1.e-30)
def mean(q):
 if not len(q):return np.nan,0
 v=np.mean(q)
 return (np.angle(v,deg=True)*.5)%180,abs(v)
def local(mask,dx,dy):
 j,i=np.where(mask&~binary_erosion(mask))
 ok=(j>30)&(i>30)&(j<mask.shape[0]-31)&(i<mask.shape[1]-31)
 j=j[ok];i=i[ok]
 p=np.column_stack([(i-mask.shape[1]//2)*dx,(mask.shape[0]//2-j)*dy])
 if len(p)<36:return None
 out=[]
 for sigma in [2.,6.]:
  z=gaussian_filter(mask.astype(float),[sigma*40/dy,sigma*40/dx])
  a,b=np.gradient(z,-dy,dx);out.append(vector(b[j,i],a[j,i]))
 v=p[cKDTree(p).query(p,k=17)[1]]
 v=v-v.mean(1,keepdims=True)
 t=(v[:,:,1]+1j*v[:,:,0])
 out.append((t**2).sum(1)/np.maximum(1.e-15,(abs(t)**2).sum(1)))
 return np.linalg.norm(p,axis=1),out
def lab():
 rng=np.random.default_rng(759)
 assert local(np.zeros((97,97),bool),40,40) is None
 a=rng.uniform(0,180,4096)
 ang=np.deg2rad(a)
 v=vector(np.cos(ang),-np.sin(ang))
 rec=np.angle(v,deg=True)*.5
 assert abs(delta(rec,a)).max()<1e-8
 for z in [rng.permutation(rec),rng.uniform(0,180,len(rec))]:
  assert sum(abs(delta(z,a))<1)<80
 # small strip edges, 4096 independently drawn orientations and offsets
 y,x=np.mgrid[64:-65:-1,-64:65];errs=[]
 for theta,r in zip(ang,rng.uniform(-6,6,len(a))):
  mask=x*np.cos(theta)-y*np.sin(theta)<r
  d,q=local(mask,40,40)
  errs.append([abs(delta(mean(w)[0],np.rad2deg(theta)))for w in q])
 print('Injected p99',np.percentile(errs,99,axis=0),'within 5 degrees',(np.array(errs)<=5).sum(0),flush=True)
 assert np.percentile(errs,99)<5
if __name__=='__main__':lab()
