import sys,os
from contextlib import chdir
from pathlib import Path
root=Path(os.environ['MH_ROOT']).resolve()
sys.path.insert(0,str(root/'routeweather'))
import air as a,earlier as e
import numpy as np
from pyproj import Geod
from scipy.optimize import brentq
from scipy.integrate import cumulative_trapezoid
from concurrent.futures import ProcessPoolExecutor
g=Geod(ellps='WGS84')
t0=-262.82;t1=19169.416;ts=np.r_[e.tobs,e.finish];h=38000*.3048
light=(94.21238,5.35385)
def inversion(windE,windN,az,target):
 along=windE*np.sin(az)+windN*np.cos(az)
 across=windE*np.cos(az)-windN*np.sin(az)
 return along+np.sqrt(target**2-across**2)
def controls():
 rng=np.random.default_rng(533);n=4096
 east,north=rng.uniform(-40,40,(2,n));az=rng.uniform(-3,3,n);ground=rng.uniform(170,280,n)
 speed=np.hypot(ground*np.sin(az)-east,ground*np.cos(az)-north)
 assert max(abs(ground-inversion(east,north,az,speed)))<1e-9
 assert min(abs(ground-inversion(np.roll(east,7),north,az,speed)))>1e-7
 d=rng.uniform(3.e6,5.e6,n)
 lon,lat,_=g.fwd(np.full(n,light[0]),np.full(n,light[1]),az/e.D,d)
 assert max(abs(g.inv(np.full(n,light[0]),np.full(n,light[1]),lon,lat)[-1]-d))<1e-6
 assert min(abs(g.inv(np.full(n,light[0]),np.full(n,light[1]),lon,np.roll(lat,1))[-1]-d))>.001
 print(n,'inverse wind and geometry controls',flush=True)
def line(yy):
 xx=brentq(lambda x:e.timing(t1,x,yy,h)-18400.,85.,100.)
 return (xx,*g.inv(*light,xx,yy)[::2])
def location(dist,az):
 x,y,z=g.fwd(np.full_like(dist,light[0]),np.full_like(dist,light[1]),np.full_like(dist,az),dist,return_back_azimuth=False)
 lat=y*e.D;u=(1-e.e2*np.sin(lat)**2)**(-.5)
 N=e.earth*u;M=e.earth*(1-e.e2)*u**3
 sn=np.sin(z*e.D)*(1+h/N);cs=np.cos(z*e.D)*(1+h/M)
 return x,y,np.arctan2(sn,cs),np.hypot(sn,cs)
def met(w,t,x,y):
 with chdir(root/'routeweather'):return a.weather(w,t,x,y,np.full_like(t,h))
def run(q):
 yy,w,kind,n=q
 xx,az,d=line(yy)
 dist=np.linspace(0.,d,n+1);x,y,hd,fac=location(dist,az);time=t0+dist/d*(t1-t0)
 for i in range(15):
  T,u,v,P=met(w,time,x,y)
  mult=np.sqrt(1.4*287.05287*T) if kind=='mach' else np.ones_like(time)
  def prop(s):
   speed=s*np.ones_like(time) if kind=='ground' else inversion(u,v,hd,s*mult)/fac
   tt=t0+cumulative_trapezoid(1/speed,dist,initial=0)
   return tt
  value=brentq(lambda s:prop(s)[-1]-t1,*((.47,1.1)if kind=='mach'else (150.,330.)))
  new=prop(value);res=max(abs(time-new));time=new
  if res<.000001:break
 assert res<1.e-6 and abs(time[-1]-t1)<1.e-7
 S=value*fac if kind=='ground'else inversion(u,v,hd,value*mult)
 V=np.hypot(S*np.sin(hd)-u,S*np.cos(hd)-v)
 mach=V/np.sqrt(1.4*287.05287*T)
 X,Y,H,B=location(np.interp(ts,time,dist),az)
 temp,U,W,_=met(w,ts,X,Y)
 S=value*B if kind=='ground' else inversion(U,W,H,value*(np.sqrt(1.4*287.05287*temp)if kind=='mach' else 1.))
 delay=e.timing(ts,X,Y,h)-np.r_[e.delays,18040]
 freq=e.frequency(ts,X,Y,np.full_like(ts,h),S/e.K,H/e.D,np.r_[e.cor,-38])-np.r_[e.tone,252]
 return dict(lat=yy,lon=xx,weather=w,kind=kind,n=n,control=value if kind=='mach' else value/e.K,mach_max=mach.max(),mach_min=mach.min(),max_delay=max(abs(delay)),max_freq=max(abs(freq)),sq=sum((delay/29)**2),**{'d'+str(i):z for i,z in enumerate(delay)},**{'f'+str(i):z for i,z in enumerate(freq)})
if __name__=='__main__':
 controls()
 args=[(-k/20,w,m,n)for k in range(700,791)for w in ('R1','R2')for m in ('ground','tas','mach')for n in (240,960)]
 with ProcessPoolExecutor(5)as p:rows=list(p.map(run,args,chunksize=6))
 e.write('wind',rows)
 for w in ('R1','R2'):
  for m in ('ground','tas','mach'):
   z=[r for r in rows if r['n']==960 and r['weather']==w and r['kind']==m]
   print(w,m,len(z),sum(r['max_delay']<=29 for r in z),sum(r['max_delay']<=58 for r in z),min(z,key=lambda r:r['sq']))
