"""Exploratory repeatability checks against AUV coverage and georeferenced controls."""
from fields import *
from scipy.signal import fftconvolve
from scipy.spatial.distance import cdist
from scipy.optimize import linear_sum_assignment
def registration(dt,au):
 # Compare 50 m local variation on 5 m grid. Fit using annulus only.
 axis=np.arange(-1200,1201,5);R=np.hypot(axis,axis[:,None])
 def variation(c):
  z,ok,x,y=c
  coords=np.meshgrid((axis-y[0])/(y[1]-y[0]),(axis-x[0])/(x[1]-x[0]),indexing='ij')
  zz=nd.map_coordinates(z,coords,order=1)
  good=nd.map_coordinates(ok.astype(float),coords,order=1)>.99
  # log-RMS of 10 m high-pass residuals, smoothed at 20 m
  v=.5*np.log1p(nd.gaussian_filter((zz-nd.gaussian_filter(zz,2))**2,4))
  weight=nd.binary_erosion(good,iterations=16)
  return v,weight
 a,ok1=variation(dt);b,ok2=variation(au)
 # Same set of pixels for all candidate offsets ±100 m per axis. At least 300 m target exclusion, even after shifts.
 valid=ok1&nd.binary_erosion(ok2,structure=np.ones((3,3)),iterations=20)&(R<950)&(R>450)
 def fit(mask):
  def conv(x,y):return fftconvolve(y,x[::-1,::-1],mode='same')[220:261,220:261]
  x=(a-a[mask].mean())*mask;s=np.linalg.norm(x)
  m=mask.astype(float)
  coef=conv(x,b)/s/np.sqrt(np.maximum(1e-8,conv(m,b*b)-conv(m,b)**2/m.sum()))
  i,j=np.unravel_index(np.argmax(coef),coef.shape)
  return (int(j)-20)*5,(int(i)-20)*5,float(coef[20,20]),float(coef[i,j]),int(mask.sum())
 return fit(valid),fit(valid&(axis>0)),fit(valid&(axis<0))
def unique(a,b,r):
 # maximize number of 1:1 pairs within r
 if not len(a) or not len(b):return 0
 M=cdist(a,b)<=r;i,j=linear_sum_assignment(-M.astype(float));return int(M[i,j].sum())
def run():
 rows=[];fits=[];tiles=[raster(i) for i in (1,0)]
 for name in ('FD0289','FE0116','FS0056'):
  dt,au=[crop(name,r) for r in tiles]
  fit=registration(dt,au)
  for section,(dx,dy,c0,cmax,n) in zip(['all','east','west'],fit):
   fits.append(dict(name=name,section=section,dx=dx,dy=dy,corr0=round(c0,3),corrPeak=round(cmax,3),samples=n))
  for t in [3.,4.]:
   p=scores(*dt,t)[1];q=scores(*au,t)[1]
   for kind,(dx,dy) in [('none',(0,0)),('annulus',fit[0][:2])]:
    for key,x,y in centers(name):
     for radius in [100,250]:
      for c,(X,Y) in zip((dt,au),[(x,y),(x+dx,y+dy)]):
       if c[1][np.hypot(c[2]-X,c[3][:,None]-Y)<=radius].mean()<.95:break
      else:
       a=p-[x,y];a=a[np.linalg.norm(a,axis=1)<=radius]
       b=q-[x+dx,y+dy];b=b[np.linalg.norm(b,axis=1)<=radius]
       rows.append(dict(name=name,threshold=t,alignment=kind,center=key,radius=radius,dt=len(a),auv=len(b),within15=unique(a,b,15),within30=unique(a,b,30),within50=unique(a,b,50)))
 save('registration',fits);save('repeats',rows)
if __name__=='__main__':run()
