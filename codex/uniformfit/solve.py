import os,sys
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.optimize import minimize
root=Path(os.environ['MH_ROOT']).resolve()
sys.path.insert(0,str(root/'earlierarc'))
import earlier as e,verify as v
assert Path(v.__file__).parent==root/'earlierarc'
keys=['turn','c0','c1','k0','k1']
ref=np.array([-1450.,185.,180.,455.,455.])
scale=np.array([200.,5.,5.,30.,30.])
lo=([-1784.,150.,155.,390.,390.]-ref)/scale
hi=([-1322.,225.,205.,495.,495.]-ref)/scale
hours=['1941','2041','2141','2241']
def epi(t,y):return np.concatenate([t-y,t+y],axis=-1)
def controls():
 rng=np.random.default_rng(416);N=4096
 A=rng.normal(size=(N,4,3));b=rng.uniform(-1,1,(N,4))
 n=np.linalg.svd(A)[0][:,:,-1]
 t=(n*b).sum(1)/np.sum(abs(n),axis=1)
 r=t[:,None]*np.sign(n)
 x=np.linalg.pinv(A)@(b-r)[:,:,None]
 check=b-(A@x)[:,:,0]
 assert abs(r-check).max()<1e-8
 assert epi(abs(t[:,None]),check).min()>-1e-8
 assert (epi(abs(t[:,None])-.01,check).min(1)<-.009).all()
 assert (epi(np.ones((N,1)),check).min(1)>0).all()
 assert (epi(np.ones((N,1)),check-3).min(1)<0).all()
 j=np.roll(np.arange(N),13);loc=rng.random((N,2))*40000
 assert np.min(np.linalg.norm(loc-loc[j],axis=1))>.1
 print('bounded, scattered, planted',N,flush=True)
def vec(z,p,g,joint):
 x,y=g.solve(z,p)
 residual=(e.timing(e.tobs,x[2:6],y[2:6],10700.)-e.delays)/29.
 if joint:
  hd,kt,h=e.profile(e.tt,z,p)
  f=e.frequency(e.tt,x,y,h,kt,hd,np.r_[9,8,e.cor,np.full(len(e.ct),-33),-38])
  residual=np.r_[residual,(f[1:6]-np.r_[88,e.tone])/7,(f[6:-1].mean()-e.cf.mean())/7]
 return e.delta(x[-1],y[-1],z)/10000.,residual
def run(arg):
 z,ls,joint=arg
 w=(np.array([float(ls[k])for k in keys])-ref)/scale
 def pars(x):return (*list(ref+scale*x[:5]),7200.)
 statuses=[]
 for dt in (6.,1.):
  g=e.Grid(dt)
  def constr(x):
   d,r=vec(z,pars(x),g,joint)
   return np.r_[d,epi(x[5],r)]
  def jac(x):
   E=np.eye(6)*.00001
   return np.array([(constr(x+a)-constr(x-a))/.00002 for a in E]).T
  x0=np.r_[w,max(abs(vec(z,pars(w),g,joint)[1]))+.002]
  result=minimize(lambda x:x[5],x0,jac=lambda x:np.eye(6)[5],method='SLSQP',bounds=[*zip(lo,hi),(0.,8.)],constraints=[
    dict(type='eq',fun=lambda x:constr(x)[:2],jac=lambda x:jac(x)[:2]),
    dict(type='ineq',fun=lambda x:constr(x)[2:],jac=lambda x:jac(x)[2:])],options=dict(maxiter=30,ftol=1.e-8))
  w=result.x[:5];statuses.append(result.status)
 p=pars(w)
 m=e.evaluate(z,p,e.Grid(.5))
 row=dict(site=ls['site'],sec=200,cal=ls['cal'],mode='joint' if joint else 'timings',transition=1200.,alt=10700.,**dict(zip(keys+['bend'],p)),**m)
 z.update(site=ls["site"],sec=200,cal=ls["cal"])
 assert v.key(z)==v.key(row)
 q=v.check(1,row,z)
 assert v.key(q)==v.key(row)
 assert q['t_delta_us']<.001 and q['f_delta_hz']<.001
 assert np.all(w>=lo-1e-7) and np.all(w<=hi+1e-7)
 freq=max(abs(m['f1839']),m['fmax'],abs(m['f2314']))
 ok=max(q['closure_m'],m['closure_m'])<.1 and max(m['tmax'],abs(m['t1828']))<=29 and freq<=7
 return dict(row,coarse=statuses[0],fine=statuses[1],prior=ls['pass'],check_m=q['closure_m'],call_peak=q['max2314'],passed=int(ok),strict=int(ok and q['max2314']<=7),turn_change=p[2]-p[1],speed_change=p[4]-p[3])
if __name__=='__main__':
 controls()
 fits=[r for r in e.read(root/'longwidth/fit.csv')if r['mode']=='bend_speed']
 states=e.read(root/'longwidth/states.csv')
 assert [(i['site'],i['cal'])for i in fits]==[(i['site'],i['cal'])for i in states] and len(states)==51
 tasks=[({k:float(s[k])for k in ('x','y','h','kt','hdg')},r,j)for s,r in zip(states,fits) for j in [False,True]]
 with ProcessPoolExecutor(5)as pool:
  out=[]
  for row in pool.map(run,tasks):
   out.append(row)
   if len(out)%10==0:print(len(out),sum(r['passed']for r in out),flush=True)
 e.write('results',out)
