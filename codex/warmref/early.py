from pathlib import Path
import sys,csv,numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicHermiteSpline
from pyproj import Transformer
import datetime as dt
R=Path(sys.argv[1])
def read(file):return list(csv.DictReader((R/(file+'.csv')).open()))
t0=dt.datetime.fromisoformat('2014-03-07T18:22:12')
def seconds(t):
 return (dt.datetime.fromisoformat('2014-03-07T'+t)-t0).total_seconds()
raw=[q.split()for q in Path('raw.txt').read_text().splitlines()]
assert [r[:4] for r in raw[:7]]==[q.split()for q in (R/'raw.txt').read_text().splitlines()]
T=np.array([seconds(t[0])for t in raw[:7]])
F=np.array([int(t[2])for t in raw[:7]])
assert np.max(abs(T-np.array([float(r['seconds'])for r in read('measurements')if r['width_us']])))<1e-9
assert abs(seconds(raw[-1][0])-seconds(raw[-2][0])-8.027)<1e-9
def project(d,v):return (d*v).sum(1)/np.linalg.norm(d,axis=1)
sat=CubicHermiteSpline([168,4668],[[18136700,38071800,1148500],[18145100,38067000,1206300]],[[1.88,-1.17,26.9],[1.89,-.92,-1.48]])
S=sat(T);dS=sat(T,1)
air=Transformer.from_crs(4979,4978,always_xy=True)
ideal=np.array([np.cos(np.deg2rad(64.5)),np.sin(np.deg2rad(64.5)),0])*42164000
A=6378137.;ep=1-(1-1/298.257223563)**2
def one(r):
 lon,lat,h,az,b,D,v0,v1,dv=[float(r[k])for k in 'lon lat h0 az mid turn v0 v1 dv'.split()]
 def components(t):
  s=np.minimum(t/354,1)
  u=np.maximum(0,np.minimum(1,np.minimum(t,354-t)/D))
  w=np.where(t<177,az,296.)
  hd=np.deg2rad(w+(b-w)*u*u*(3-2*u))
  v=((1-s)*v0+s*v1+4*dv*s*(1-s))*1852/3600
  return v*np.sin(hd),v*np.cos(hd)
 def rhs(t,z):
  east,north=components(t)
  N=A/np.sqrt(1-ep*np.sin(z[1])**2)
  M=N**3*(1-ep)/A**2
  return east/((N+h)*np.cos(z[1])),north/(M+h)
 x,y=solve_ivp(rhs,[0,T[-1]],np.deg2rad([lon,lat]),t_eval=T,rtol=2e-12,atol=1e-13,max_step=6,method='DOP853').y
 U,V=components(T)
 s,c=np.sin(x),np.cos(x)
 E=np.c_[-s,c,0*s];N=np.c_[-c*np.sin(y),-s*np.sin(y),np.cos(y)]
 vel=U[:,None]*E+V[:,None]*N
 P=np.array(air.transform(np.rad2deg(x),np.rad2deg(y),0*x+h)).T
 G=np.array(air.transform(np.rad2deg(x),np.rad2deg(y),0*x)).T
 # Prior connector uses WGS84 geodesic scaled by A/(A+h) to represent motion on Earth's surface.
 # Resolve this first-order convention analytically for both ellipsoid radii.
 Rn=A/np.sqrt(1-ep*np.sin(y)**2);Rm=Rn**3*(1-ep)/A**2
 ground=vel*A/(A+h)
 approx=((U*(1+h/Rn))[:,None]*E+(V*(1+h/Rm))[:,None]*N)*A/(A+h)
 def freq(w,gr):
  return 161-3*(T-195)/871+(1646652500*(project(S-P,w-dS)-project(ideal-G,gr))-3615152500*project(S-[-2368800,4881100,-3342000],dS))/299792458
 return F-freq(approx,ground),F-freq(vel,vel)
rows=read('cases')
assert len(rows)==71
z,direct=np.array([one(r)for r in rows]).transpose(1,0,2)
alt=z.copy()
by={(r['w'],r['kind'],r['sm']):r for r in read('radio') if r['mode']=='ray'}
for j,r in enumerate(rows):
 k=by[r['w'],r['kind'],r['sm']]
 alt[j,-2:]=[-float(k[i]) for i in ('freq1','freq2')]
ratio=1-(253-159)*140/(642*61)
time=(270-184)*240/930
curve=ratio**((T[1:]-T[1])/time)
out=[]
for label,q in [('connector',z),('pressure',alt),('groundcomp',direct)]:
 er=np.max(abs(q[:,1:]-q[:,1:2]*curve),axis=1);out.append(er)
 print(label,'three five seven ten Hz',*[int((er<=i).sum()) for i in [3,5,7,10]],'first shift range',np.round([min(q[:,0]),max(q[:,0])],3))
 ans=read('routes')
 if label!='groundcomp':
  ref=np.array([float(r['historical_template_hz_max'if label=='connector'else 'alternate_hz_max'])for r in ans])
  assert np.max(abs(er-ref))<.0001
  print('max difference Hz',round(float(np.max(abs(er-ref))),6))
 assert np.max(q[:,0])<-7 and np.min(q[:,1])>100
assert [(e<=5).sum()for e in out[:2]]==[8,53]
print('ACK shift',np.round([z[:,1].min(),z[:,1].max()],4))
print('feasible assigned warmup including first under +/-7',sum((z[:,0]+7>=0)&(z[:,0]+7>=z[:,1]-7)))
print('possible signed effect at end if earlier exponential began at request',np.round(np.array([min(z[:,1]),max(z[:,1])])*(ratio**(-8.027/time)-1),3))
