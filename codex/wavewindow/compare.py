from pathlib import Path
import numpy as np,csv,hashlib,datetime as dt
from scipy.interpolate import RegularGridInterpolator
from scipy.stats import spearmanr
from pyproj import Geod
geod=Geod(ellps='WGS84')
def when(t):
 return (dt.datetime(2026,12,6)+dt.timedelta(hours=float(t))).isoformat(timespec='minutes')
def interp(axes,field,pts):
 return RegularGridInterpolator(axes,field)(pts)
def plain(axes,field,pts):
 z=np.zeros(len(pts))
 q=[(x-a[0])/(a[1]-a[0])for x,a in zip(pts.T,axes)]
 p=np.minimum(np.floor(q).astype(int),np.array([len(a)-2 for a in axes])[:,None]);r=q-p
 assert r.min()>=-1.e-8 and r.max()<1.000001
 for a,b,c in np.ndindex(2,2,2):
  d=np.array([a,b,c])[:,None]
  z+=field[tuple(p+d)]*np.prod(np.where(d,r,1-r),axis=0)
 return z
def tests():
 N=4096;g=np.random.default_rng(205)
 axes=[np.arange(0,187,3),np.arange(-36,-33.99,.5),np.arange(90.5,93.51,.25)]
 pts=np.stack([g.uniform(a[0],a[-1],N) for a in axes],1)
 def f(t,y,x):return (1+t/200)*(1+(y+36)/2)*(1+x-90)
 field=f(*np.meshgrid(*axes,indexing='ij'))
 actual=interp(axes,field,pts);true=f(*pts.T)
 assert max(abs(true-actual))<1.e-10 and max(abs(true-plain(axes,field,pts)))<1.e-10
 assert np.sum(abs(true[g.permutation(N)]-actual)<1.e-10)<10
 assert np.sum(abs(f(np.roll(pts[:,0],5),*pts[:,1:].T)-actual)<1.e-10)==0
 velocity=g.uniform(0,12,N);direction=g.uniform(0,360,N)
 x,y,_=geod.fwd(pts[:,2],pts[:,1],direction,926*velocity)
 est=geod.inv(pts[:,2],pts[:,1],x,y)[2]/926.
 assert abs(velocity-est).max()<1.e-8 and np.sum(abs(velocity-np.roll(est,37))<1.e-8)==0
 print(N,'matched, scrambled and rolled control tests')
def run():
 z=np.load('waves.npz');p=np.load('positions.npy');t=np.arange(len(p))/2
 speed=geod.inv(*p[:-1].T,*p[1:].T)[2]/926
 assert 184<=t[-1]<=186
 print('fixes',len(t),when(t[-1]))
 def series(j,t,p):
  grid=[z[k+j] for k in 'tyx']
  pts=np.c_[t,p[:,1],p[:,0]]
  field=z['noaa'if j=='n'else 'ecmwf']
  out=[]
  for a in range(2):
   vals=interp(grid,field[:,a],pts)
   assert abs(vals-plain(grid,field[:,a],pts)).max()<1.e-8
   out.append(vals)
  return out
 results=[]
 windows=[('early',116+12.5/60),('launch',117.5),('late',118),('pickup',182.5),('finish',183),('last',t[-1])]
 for j in ['n','e']:
  h,period=series(j,t,p)
  results.extend([h,period])
  hs=(h[1:]+h[:-1])/2.
  smooth=np.convolve(hs,np.ones(12)/12,mode='valid')
  print(j,'6h rolling min/max',smooth.min(),when(t[smooth.argmin()]),smooth.max(),when(t[smooth.argmax()]))
  idx=np.arange(len(speed))
  rho=np.array([spearmanr(speed,np.roll(hs,k)).statistic for k in idx])
  print('rho',rho[0],'as extreme',sum(abs(rho)>=abs(rho[0])),len(rho),'slow/fast medians',np.median(hs[speed<=1]),np.median(hs[speed>1]),'slow count',sum(speed<=1))
  for k,w in windows:
   spot=np.array([[np.interp(w,t,l)for l in p.T]])
   val,per=series(j,np.array([w]),spot)
   print(k,when(w),val[0],per[0],sum(h<=val[0])/len(t))
 with open('track.csv','w') as f:
  out=csv.writer(f);out.writerow(['utc','lon','lat','next_kt','noaa_hs','noaa_peak','ecmwf_hs','ecmwf_peak'])
  for i,w in enumerate(t):out.writerow([when(w),*p[i],round(speed[i],5)if i<len(speed)else '',*[round(a[i],5)for a in results]])
 print('disagreement median max',np.median(abs(results[0]-results[2])),max(abs(results[0]-results[2])))
 for cut in [2,3,4,5]:
  a,b=[c<=cut for c in results[::2]]
  print(cut,'both below',sum(a&b),'split',sum(a!=b),'both above',sum(~a&~b))
if __name__=='__main__':tests(); run()
