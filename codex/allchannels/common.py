import sys,os
from contextlib import chdir
from pathlib import Path
import numpy as np
root=Path(os.environ['MH_ROOT']).resolve()
sys.path[:0]=[str(root/'earlierarc'),str(root/'locationwidth')]
import earlier as e,polar as a
def bounds(error,tol):
 lo=-tol-error;hi=tol-error
 return np.max(lo,axis=-1),np.min(hi,axis=-1)
def controls():
 n=4096;rng=np.random.default_rng(91)
 tol=np.array([7]*6+[13]*2);bias=rng.uniform(-4,4,(n,1))
 errors=rng.uniform(-.5,.5,(n,8))*tol-bias;errors[:,0]=-7-bias[:,0];errors[:,4]=7-bias[:,0]
 l,h=bounds(errors,tol)
 assert max(abs(l-bias[:,0]))<1.e-10 and max(abs(h-l))<1.e-10
 shuffled=np.roll(bias,7,axis=0)
 assert (np.max(abs(errors+shuffled)/tol,axis=1)>1).all()
 errors[:,-1]+=40
 l,h=bounds(errors,tol);assert (l>h).all()
 print(n,'verified',flush=True)
def terminal():
 with chdir(root/'locationwidth'):winds=a.winds()
 air,q=a.build(200,217,step=.1,poststep=.15,hold_override=34,slope=1.)
 assert q[-1]
 ids=[np.argmin(abs(air[:,0]-t))for t in (-509.488,0.,8.027)]
 v={}
 for z in e.read(root/'longwidth/states.csv'):
  wind=z['cal'];p=tuple(float(z[k])for k in ('lon','lat'))
  data,states=a.fly(winds[wind],p,air,np.array([275.]),skip=1,passes=3)
  assert max(a.score(data,m)[0]for m in ['DST','alternative'])<=1
  assert abs(states[0,0,0]-float(z['x']))<1.e-7 and abs(states[0,0,1]-float(z['y']))<1.e-7
  diff=[]
  for j,(x,y,u,w) in zip(ids,states[0]):
   t,h,kt,hd,_,_,sink=air[j];d=sink*.3048/60
   speed=np.sqrt((kt*e.K)**2-d*d)
   vel=speed*np.exp(1j*np.deg2rad(hd+275.))+w+1j*u
   diff.append(e.frequency(19169.416+t,x,y,h,abs(vel)/e.K,np.angle(vel,deg=True),-38,d))
  assert max(abs(data[0,1::2]-diff))<1.e-4
  v[(z['site'],wind)]=np.asarray(diff)-[252,182,-2]
 assert len(v)==51
 return v
def run():
 controls();v=terminal()
 voice={(r['site'],r['wind'],r['model']):r for r in e.read(root/'twocalls/intervals.csv')}
 fits=[r for r in e.read(root/'longwidth/fit.csv')if r['mode']=='bend_speed']+e.read(root/'uniformfit/results.csv')
 assert len(voice)==len(fits)==153
 out=[]
 for r in fits:
  k=r['site'],r['cal'];m=r['mode']
  z=voice[(*k,m)];res=v[k]
  # One pair of extrema exactly reproduces the 80 voice constraints.
  errors=np.r_[-7-float(z['lower']),7-float(z['upper']),[float(r['f'+s])for s in ('1941','2041','2141','2241')],res]
  tol=np.array([7.]*7+[13.]*2)
  l,h=bounds(errors,tol);l0,h0=bounds(errors[:-2],tol[:-2])
  assert l>=l0 and h<=h0
  shifted=np.arange(-3.,3.01,.05)
  direct=(np.abs(shifted[:,None]+errors)<=tol).all(axis=1)
  assert np.array_equal(direct,(shifted>=l)&(shifted<=h))
  out.append(dict(site=k[0],wind=k[1],model=m,timing=int(max(abs(float(r['t1828'])),float(r['tmax']))<=29),low=l,high=h,no_final_low=l0,no_final_high=h0,minus_two=int(l<=-2<=h),feasible=int(l<=h),f0011=res[0],f0019a=res[1],f0019b=res[2],lb=int(np.argmax(-tol-errors)),ub=int(np.argmin(tol-errors))))
 e.write('common',out)
 for m in ['bend_speed','timings','joint']:
  q=[i for i in out if i['model']==m]
  print(m,'minus_two',sum(i['minus_two']for i in q),'any',sum(i['feasible']for i in q),'both',sum(i['timing']*i['feasible']for i in q))
  print('combined',max(i['low']for i in q),min(i['high']for i in q),'extremes',set(i['lb']for i in q),set(i['ub']for i in q))
  print('without final',max(i['no_final_low']for i in q),min(i['no_final_high']for i in q))
if __name__=='__main__':run()
