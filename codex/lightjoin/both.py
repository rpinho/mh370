import os,sys
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
from scipy.integrate import solve_ivp
from concurrent.futures import ProcessPoolExecutor
root=Path(os.environ['MH_ROOT']).resolve()
sys.path[:0]=[str(root/'sumatra'),str(root/'earlierarc')]
assert (root/'sumatra/light.py').is_file()
import light as l,earlier as e
assert Path(l.__file__).resolve()==root/'sumatra/light.py'
from pyproj import Geod
from scipy.optimize import root as solve
geo=Geod(ellps='WGS84')
e.tt=np.r_[-1905.096,-1204.646,l.t0,e.tobs,15302.032,e.finish]
low=np.array([-1784.,150.,155.,390.,390.]);high=np.array([-1322.,225.,205.,495.,495.])
ref=np.array([-1450.,185.,180.,455.,455.]);scale=np.array([200.,5.,5.,30.,30.])
def decode(x):return (*list(ref+x[:5]*scale),7200.)
def evaluate(z,p,g):
 x,y=g.solve(z,p)
 a,v,h=e.profile(e.tt,z,p)
 obs=e.timing(e.tt,x,y,h)
 f=e.frequency(e.tt,x,y,h,v,a,np.r_[9,8,8,e.cor,-33,-38])
 err=obs[3:7]-e.delays
 fq=f[[0,1,3,4,5,6,7,8]]-[144.,88.,111.,141.,168.,204.,219.,252.]
 return dict(light_m=geo.inv(x[2],y[2],*l.p)[2],arrival_m=geo.inv(x[-1],y[-1],z['x'],z['y'])[2],tmax=max(abs(err)),t1828=obs[0]-12480.,fmax=max(abs(fq[1:])),f1828=fq[0],f1941=fq[2],f2315=fq[-2],**{'t'+k:val for k,val in zip(['1941','2041','2141','2241'],err)})
def other(z,p):
 def ode(t,y):
  lon,lat=y
  a,k,h=e.profile(t,z,p)
  ca=np.cos(lat);d=np.hypot(6378137.*ca,6356752.314245*np.sin(lat))
  return k*e.K*np.sin(a*e.D)/(ca*(6378137.**2/d+h)),k*e.K*np.cos(a*e.D)/((6378137.*6356752.314245)**2/d**3+h)
 s=solve_ivp(ode,(e.start,e.finish),np.deg2rad([e.x0,e.y0]),method='DOP853',atol=1.e-13,rtol=1e-11,max_step=45,t_eval=e.tt)
 assert s.success
 x,y=np.rad2deg(s.y)
 return geo.inv(x[2],y[2],*l.p)[2],geo.inv(x[-1],y[-1],z['x'],z['y'])[2]
def four(z,p,g):
 x,y=g.solve(z,p)
 return np.r_[x[2],y[2],x[-1],y[-1]]
def controls():
 l.controls()
 g=e.Grid(15.);z={'hdg':157.,'kt':350.,'h':2232.}
 a=np.zeros(5)
 def move(x):return four(z,decode(np.r_[0,x]),g)
 b=move(a[1:]);J=np.array([(move(r)-move(-r))/.0002 for r in np.eye(4)*.0001]).T
 rng=np.random.default_rng(47);r=rng.uniform(-.12,.12,(4096,4))
 d=r@J.T
 assert np.max(abs(d@np.linalg.inv(J).T-r))<1.e-8
 assert np.all(np.linalg.norm(np.roll(d,1,axis=0)@np.linalg.inv(J).T-r,axis=1)>1.e-5)
 for q in r[:24]:
  k=move(q)
  w=solve(lambda m:move(m)-k,np.zeros(4))
  assert w.success and np.max(abs(w.x-q))<1e-6
 print('join controls passed',flush=True)
def run(task):
 z,delay,r=task
 hi=high.copy();hi[0]+=delay
 w=(np.array([float(r[k])for k in ['turn','c0','c1','k0','k1']])-ref)/scale
 target=np.array([*l.p,z['x'],z['y']])
 for step in [10.,1.]:
  g=e.Grid(step)
  def c(x):
   lon,lat=g.solve(z,decode(x))
   join=np.array([lon[2],lat[2],lon[-1],lat[-1]])-target
   err=(e.timing(e.tobs,lon[3:7],lat[3:7],10700.)-e.delays)/29.
   return np.r_[join,x[-1]-err,x[-1]+err]
  def jac(x):
   return np.array([(c(x+u)-c(x-u))/.00002 for u in np.eye(6)*1.e-5]).T
  res=minimize(lambda x:x[-1],np.r_[w,2.],jac=lambda x:np.eye(6)[5],bounds=[*zip((low-ref)/scale,(hi-ref)/scale),(0.,40.)],constraints=[dict(type='eq',fun=lambda x:c(x)[:4],jac=lambda x:jac(x)[:4]),dict(type='ineq',fun=lambda x:c(x)[4:],jac=lambda x:jac(x)[4:])],method='SLSQP',options={'ftol':2e-9,'maxiter':28})
  w=res.x[:5]
 p=decode(w)
 j=evaluate(z,p,e.Grid(.5));u,v=other(z,p)
 joined=int(max(j['light_m'],j['arrival_m'],u,v)<.1)
 return dict(site=r['site'],wind=r['cal'],extra=delay,status=res.status,turn=p[0],c0=p[1],c1=p[2],k0=p[3],k1=p[4],**j,check_light=u,check_arrival=v,joined=joined,pass_t=int(joined and max(abs(j['t1828']),j['tmax'])<=29),pass_f=int(joined and max(abs(j['f1828']),j['fmax'])<=7))
if __name__=='__main__':
 controls()
 arrivals={(r['site'],r['cal']):{k:float(r[k])for k in ['x','y','kt','hdg','h']}for r in e.read(root/'longwidth/states.csv')}
 rows=[r for r in e.read(root/'uniformfit/results.csv')if r['mode']=='joint']
 with ProcessPoolExecutor(5)as pool:
  out=[]
  for a in pool.map(run,[(arrivals[r['site'],r['cal']],delay,r) for r in rows for delay in [0,120]]):
   out.append(a)
   if len(out)%10==0:print(len(out),sum(z['joined']for z in out),flush=True)
 e.write('fits',out)
