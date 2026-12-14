import os,sys
from pathlib import Path
import numpy as np
from pyproj import Transformer
root=Path(os.environ['MH_ROOT']).resolve()
sys.path.insert(0,str(root/'earlierarc'))
import earlier as e
def interval(r):return -7-r.min(axis=-1),7-r.max(axis=-1)
def tests():
 rng=np.random.default_rng(456);n=4096
 correction=rng.uniform(-10,10,(n,1));z=rng.uniform(-6,6,(n,80))-correction
 z[:,0]=-7-correction[:,0];z[:,-1]=7-correction[:,0]
 a,b=interval(z);assert max(abs(a-correction[:,0]))<1e-10 and max(abs(a-b))<1e-10
 # Mispaired route corrections must miss a tight endpoint.
 wrong=np.roll(correction,17,axis=0)
 assert np.all(np.max(abs(z+wrong),axis=1)>7)
 # Randomly mismatch early and late records across readings with separate baselines.
 baseline=np.concatenate([rng.uniform(83,90,(n,51)),rng.uniform(212,225,(n,29))],axis=1)
 received=baseline-z
 assert np.all(np.max(abs(baseline-received+correction),axis=1)<7+1.e-9)
 assert np.all(np.max(abs(baseline-received[:,rng.permutation(80)]+correction),axis=1)>7)
 z[:,0]-=.01;a,b=interval(z);assert (a>b).all()
 q=np.arange(n);p=np.roll(q,12);assert (abs(correction[q]-correction[p])>1e-10).all()
 assert np.all(np.diff(np.sort(rng.random((n,80)),axis=1),axis=1)>0)
 time=np.tile(np.arange(80.),(n,1));time[:,[3,5]]=time[:,[5,3]]
 assert not np.any(np.all(np.diff(time,axis=1)>=0,axis=1))
 print('passed',n,'controls')
def stamp(s):
 h,m,t=s.split(':');return (int(h)-19)*3600+int(m)*60+float(t)
tr=Transformer.from_crs(4979,4978,always_xy=True)
def alt(t,x,y,h,v,a,b):
 p=np.array(tr.transform(x,y,h));r=np.array(tr.transform(x,y,h*0.))
 lon=np.deg2rad(x);lat=np.deg2rad(y);a=np.deg2rad(a)
 ve=v*1852./3600*np.sin(a);vn=v*1852./3600*np.cos(a)
 vel=np.array([-ve*np.sin(lon)-vn*np.sin(lat)*np.cos(lon),ve*np.cos(lon)-vn*np.sin(lat)*np.sin(lon),vn*np.cos(lat)])
 def d(dt):
  sat=e.SAT(t+dt).T
  norm=lambda s:np.linalg.norm(s,axis=0)
  return (1646652500*(norm(sat-p-vel*dt)-norm(e.ideal[:,None]-r-vel*dt))+3615152500*norm(sat-e.perth[:,None]))/299792458.
 return 150+b-(d(.1)-d(-.1))/.2
def run():
 calls=e.read('calls.csv')
 t=np.array([stamp(r['utc']) for r in calls]);f=np.array([int(r['hz']) for r in calls])
 assert np.all(np.diff(t)>=0) and len(set((r['utc'],r['channel']) for r in calls))==len(t)==80
 early=t<0;assert early.sum()==51 and np.max(abs(t[~early]-e.ct))<1e-7 and np.array_equal(f[~early],e.cf)
 print('channels',np.unique([q['channel']for q in calls],return_counts=True))
 b=np.where(early,8,-33)
 arrivals={(z['site'],z['cal']):{k:float(z[k])for k in ['x','y','h','kt','hdg']}for z in e.read(root/'longwidth/states.csv')}
 fits=[r for r in e.read(root/'longwidth/fit.csv')if r['mode']=='bend_speed']+e.read(root/'uniformfit/results.csv')
 assert len(fits)==153
 e.tt=np.r_[t,e.finish];g=e.Grid(.5);out=[]
 for r in fits:
  z=arrivals[(r['site'],r['cal'])]
  p=tuple(float(r[k])for k in ['turn','c0','c1','k0','k1','bend'])
  xx,yy=g.solve(z,p);x,y=xx[:-1],yy[:-1]
  assert np.linalg.norm(e.delta(xx[-1],yy[-1],z))<.1
  a,v,h=e.profile(t,z,p)
  yhat=e.frequency(t,x,y,h,v,a,b);delta=max(abs(alt(t,x,y,h,v,a,b)-yhat));assert delta<.0001
  residual=yhat-f;assert abs(residual[~early].mean()-float(r['f2314']))<1.e-5
  lower,upper=interval(residual);early_l,early_u=interval(residual[early]);late_l,late_u=interval(residual[~early])
  assert abs(lower-max(early_l,late_l))+abs(upper-min(early_u,late_u))<1.e-7
  other=max(float(r['tmax'])/29,abs(float(r['t1828']))/29,float(r['fmax'])/7)<=1
  out.append(dict(site=r['site'],wind=r['cal'],model=r['mode'],other=int(other),lower=lower,upper=upper,early_low=early_l,early_high=early_u,late_low=late_l,late_high=late_u,fd_Hz=delta))
 assert len(out)==153 and all(r['lower']<=-2<=r['upper']<0 for r in out)
 assert all(r['other']for r in out if r['model']=='timings')
 e.write('intervals',out)
 for m in ('bend_speed','timings','joint'):
  rows=[r for r in out if r['model']==m]
  print(m,'other',sum(i['other']for i in rows),'shared',max(i['lower']for i in rows),min(i['upper']for i in rows),'difference',max(i['fd_Hz']for i in rows))
  for c in range(-3,4):
   ok=[i for i in rows if i['lower']<=c<=i['upper']]
   print(c,len(ok),sum(i['other']for i in ok))
if __name__=='__main__':tests();run()
