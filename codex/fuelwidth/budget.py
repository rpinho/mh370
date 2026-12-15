from pathlib import Path
from contextlib import chdir
import os,sys
root=Path(os.environ['MH_ROOT']).resolve()
sys.path.insert(0,str(root/'fuelrange'))
with chdir(root/'fuelrange'):
 import fuel as f,smooth as s
import earlier as e,air
import numpy as np
def controls():
 rng=np.random.default_rng(2014);n=4096
 a=rng.uniform(0,1,n);m=f.Z*np.expm1(f.L*a)
 assert max(abs(np.log1p(m/f.Z)/f.L-a))<1.e-9
 assert min(abs(np.log1p(m/f.Z)/f.L-np.roll(a,1)))>1.e-9
 # Exact linear interpolation along one flight-level row.
 v=rng.uniform(443,466,n);r,o=f.interp(350.,v)
 assert max(abs(r-((466.-v)/6.2+(v-443.)/5.9)/23.))<1.e-12 and not o.any()
 assert min(abs(r-np.roll(r,1)))>1.e-12
 y=rng.uniform(1,5,n);wind=rng.uniform(-25,25,n)
 assert max(abs(np.hypot(y*70-wind,0)+wind-y*70))<1e-7
 assert min(abs(np.hypot(y*70-wind,0)+np.roll(wind,10)-y*70))>1e-7
 print(n,'controls')
def track(r,step):
 t=np.linspace(e.start,f.drop,int(np.ceil((f.drop-e.start)/step))+1)
 z=dict(kt=350,hdg=157,h=2231)
 p=[float(r[k])for k in ['turn','c0','c1','k0','k1','bend']]
 def state(t):
  a,k,h=e.profile(t,z,p)
  assert np.all(h==10700.)
  return k*e.K*np.sin(a*e.D),k*e.K*np.cos(a*e.D),h
 ue,un,h=state(t)
 u,v,zmid=state((t[1:]+t[:-1])/2)
 x,y=e.move(e.x0,e.y0,u*np.diff(t),v*np.diff(t),zmid)
 with chdir(root/'routeweather'):
  T,wx,wy,P=air.weather(r['cal'],t,np.r_[e.x0,x],np.r_[e.y0,y],h)
 a=np.array([np.gradient(ue,t,edge_order=2)/e.G,np.gradient(un,t,edge_order=2)/e.G,np.ones_like(t)])
 rel=np.array([ue-wx,un-wy,np.zeros_like(t)])
 V=np.linalg.norm(rel,axis=0);tan=(a*rel).sum(axis=0)/V
 lift=(a*a).sum(axis=0)-tan**2
 return t,h,P,T,V,tan,lift,.5*V*V*P*100*427.8/(f.R*T)
def piece(path):
 t,h,p,T,V,tangent,n2,qS=path
 H=f.pressure_height(p);temp=np.sqrt(T/f.standard(H))
 rate,out=f.interp(H/30.48,V/f.K/temp)
 b=np.zeros_like(t)
 for i in range(20):
  dyn=qS/(f.Z*np.exp(f.L*b)*f.G)
  ratio=(.034*dyn+.051*n2/dyn+tangent)/(.034*dyn+.051/dyn)
  q=f.cumulative_trapezoid(rate*temp*np.maximum(.1,ratio)/3600,t,initial=0)
  new=q[-1]-q
  error=max(abs(new-b));b=new
  if error<1.e-10:break
 assert error<1.e-10
 fuel=f.Z*np.expm1(f.L*b[0])
 assert abs(fuel-f.evalpath(path)['required_kg'])<.001
 return fuel
def run():
 controls()
 fit=s.fit(f.table);out=[]
 for r in e.read(root/'uniformfit/results.csv'):
  if r['mode']!='timings' or r['cal']=='ERA5':continue
  for step in (10.,2.):
   path=track(r,step)
   t,h,p,T,V,tan,n2,qS=path
   local=piece(path);global_=s.trajectory(fit,path)
   mach=V/np.sqrt(1.4*f.R*T)
   out.append(dict(km=r['site'],wind=r['cal'],step=step,local=local,smooth=global_,local_remainder=f.F-local,smooth_remainder=f.F-global_,mach=mach.max(),kcas=air.kcas(mach,p).max(),outside_min=f.evalpath(path)['extrap_min']))
 assert len(out)==68
 e.write('fueltest',out)
 for k in ['local','smooth','mach','kcas','outside_min']:
  vals=np.array([i[k]for i in out]).reshape(-1,2);print(k,vals[:,1].min(),vals[:,1].max(),'step',np.max(abs(np.diff(vals,axis=1))))
 for w in ('R1','R2'):
  q=[i for i in out if i['step']==2 and i['wind']==w]
  for k in ['local','smooth']:print(w,k,'diff',q[-1][k]-q[0][k])
if __name__=='__main__':run()
