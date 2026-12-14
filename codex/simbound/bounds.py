from pathlib import Path
import csv,hashlib,zipfile
import numpy as np
from scipy.interpolate import CubicHermiteSpline,PchipInterpolator,CubicSpline
C=299792458.;K=1646652500/C;L=3615152500/C;lag=8.027
guess=np.array([18178400.,38050800.,390500.]);velocity=np.array([1.5,-1.58,-83.21])
peri=np.array([-2368800.,4881100.,-3342000.])
ideal=42164000*np.array([np.cos(np.deg2rad(64.5)),np.sin(np.deg2rad(64.5)),0])
fit=CubicHermiteSpline([-600,0],np.array([[18177500.,38051700.,440000.],guess]),np.array([[1.60,-1.51,-81.88],velocity]))
def norm(x):return np.linalg.norm(x,axis=-1)
def sat(ep):
 t=np.array([-30.584,-30.584+lag])
 if ep=='spline':return fit(t),fit(t,1)
 return guess+t[:,None]*velocity,np.repeat([velocity],2,axis=0)
def save(name,rows):
 with open(name+'.csv','w',newline='')as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def dataset():
 assert hashlib.sha256(Path('boeing.zip').read_bytes()).hexdigest()=='e400ac73478dff8698cd344a69d7969804f6adb0eb2121d5cacd3b58d63111db'
 z=zipfile.ZipFile('boeing.zip')
 for i in range(1,11):
  a=np.loadtxt(z.open(f'Case {i:02}.csv'),delimiter=',',skiprows=1)
  assert np.array_equal(a[:,0],np.arange(len(a)))
  p=a[:,1:]*[1852,1852,.3048]
  assert 0<p[:,2].min() and p[:,2].max()<13000
  yield i,p
def constants(ep='spline',bt=150):
 s,v=sat(ep);R=C*.5e-6*(495679+18400)-norm(s[0]-peri)
 dr=C*.5e-6*bt
 # WGS84 radius bounds hold globally for 0..13 km ellipsoid height.
 a,b=6356752.,6391137.
 proj=lambda r,d:(norm(s[0])**2-r*r-d*d)/(2*r*d)
 # geodetic normal differs from geocentric radial by at most .00336 rad.
 lo=(proj(b,R+dr)-.00336)*K;hi=(proj(a,R-dr)+.00336)*K
 # Include ≤4 km of 3D motion and ≤4km horizontal surface difference.
 # 4km exceeds integrated 400 m/s for any lag tested, including rounded/smooth versions.
 d=R-dr-4000-norm(s[1]-s[0]);d0=norm(ideal)-6378137.
 dv=norm(v[0]-v[1]);ds=norm(s[1]-s[0])
 du=(4000+ds)/d;du0=4000/d0
 # local frame rotation ≤ |Δlatitude|+|Δlongitude| ≤ 4000/6.33e6*(1+sec(40)).
 frame=4000/6330000*(1+1/np.cos(np.deg2rad(40)))
 eps=(norm(s-ideal).max()+13000)/min(d,d0)
 ground=ds/norm(s-peri).min()
 return dict(lo=lo,hi=hi,hor=K*eps,dh=K*(du+du0+eps*frame),dz=K*(du+frame),
  prop=K*(dv+du*norm(v).max())+L*(dv+ground*norm(v).max()))
def envelope(dv,v1,coef):
 z=dv[...,2]
 a=coef['lo']*z;b=coef['hi']*z
 err=coef['hor']*norm(dv[...,:2])+coef['dh']*norm(v1[...,:2])+coef['dz']*abs(v1[...,2])+coef['prop']
 return np.minimum(a,b)-err,np.maximum(a,b)+err
def interp(t,v,u):
 return np.stack([np.interp(u,t,c)for c in v.T],axis=-1)
def slopes(p,w,dt):
 t=np.arange(len(p)-w)+w/2
 v=(p[w:]-p[:-w])/w
 # Union of breakpoints ensures coverage of every continuous phase.
 a=np.unique(np.r_[t[t<=t[-1]-dt],(t-dt)[t-dt>=t[0]]])
 return a,interp(t,v,a),interp(t,v,a+dt)
def analyze():
 out=[];table=[]
 for ep in ['spline','linear']:
  for bt in [150,500]:
   coef=constants(ep,bt)
   print(ep,bt,{k:round(v,7)for k,v in coef.items()})
   for i,p in dataset():
    for w in [1,2,4]:
     for dt in [7.,8.,lag,9.]:
      a,v,u=slopes(p,w,dt)
      l,h=envelope(v-u,u,coef);idx=h.argmax()
      assert max(norm(v).max(),norm(u).max())<400
      # independent ±0.5 ft at endpoint -> velocity error 1 ft/w,
      # ±2 m per projected coordinate -> horizontal velocity vector error 4sqrt2 /w.
      rounding=(2*coef['hi']+coef['dz'])*.3048/w+(2*coef['hor']+coef['dh'])*4*np.sqrt(2)/w
      out.append(dict(ephem=ep,tolerance_us=bt,case=i,width=w,lag=dt,upper_at_start=round(h[0],6),max_lower=round(l.max(),6),
       peak_upper=round(h[idx],6),peak_phase=round(a[idx],6),peak_dz=round((v-u)[idx,2],6),peak_dxy=round(norm((v-u)[idx,:2]),6),rounding=round(rounding,6),
       can_cross=int(h[0]<184<l.max()),uncertain_deficit=round(132-h[idx]-rounding,6)))
      if bt!=150 or ep!='spline' or dt!=lag:continue
      for rem in [0,160,300,496.75,556.75]:
       # include the cutoff if it falls strictly between two vertices
       stop=len(p)-1-dt-rem
       if stop<a[0]:continue
       ix=a<stop
       high=max(np.interp(stop,a,h),h[ix].max(initial=-np.inf))
       table.append(dict(case=i,width=w,minimum_remaining=rem,upper=round(high,6),rounded_upper=round(high+rounding,6)))
 save('bounds',out);save('tails',table)
if __name__=='__main__':analyze()
