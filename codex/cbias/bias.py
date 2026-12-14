from pathlib import Path
import sys,os
import numpy as np
root=Path(os.environ['MH_ROOT']).resolve()
sys.path[:0]=[str(root/'earlierarc'),str(root/'twocalls')]
import earlier as e
import compare as c
assert Path(c.__file__).parent==root/'twocalls'
V=25.**2
S=7.**2
def analytical(x):
 n=x.shape[1]
 post=1/(1/V+n/S)
 d=-post*x.sum(1)/S
 mahal=((x+d[:,None])**2).sum(1)/S+d*d/V
 return d,post,mahal
def kalman(x):
 d=np.zeros(len(x));v=V;mahal=np.zeros(len(x))
 for col in x.T:
  z=-col-d
  mahal+=z*z/(v+S)
  d+=v*z/(v+S)
  v*=S/(v+S)
 return d,v,mahal
def check(x):
 k=kalman(x);a=analytical(x)
 for l,r in zip(k,a):assert np.max(np.abs(l-r))<1e-8
 cov=V+S*np.eye(x.shape[1]);z=np.linalg.solve(cov,x.T).T
 assert max(abs(np.sum(z*x,axis=1)-a[-1]))<1.e-8
 return a
def lab():
 n=4096;rng=np.random.default_rng(29258)
 b=rng.uniform(-30,30,n);eps=rng.normal(0,5,(n,7))
 eps-=eps.mean(axis=1,keepdims=True)
 d,p,m=check(eps-b[:,None]);corrected=d*(1+S/(V*7))
 assert max(abs(corrected-b))<1e-9
 assert sum(abs(corrected-rng.permutation(b))<1e-8)<10
 assert abs(check(eps)[0]).max()<1e-8
 check(rng.normal(0,40,(n,7)))
 # All entries matter in the maximum error check, including embedded outliers.
 good=rng.uniform(-6.99,6.99,(n,80));assert (abs(good).max(1)<7).all()
 good[np.arange(n),rng.integers(0,80,n)]=7.1
 assert (abs(good).max(1)>7).all()
 print('4096 injections, scrambled pairs, zero means, outliers and direct covariance checks passed.')
def run():
 lab()
 calls=e.read(root/'twocalls/calls.csv');t=np.array([c.stamp(r['utc'])for r in calls]);freq=np.array([int(r['hz'])for r in calls]);b=np.where(t<0,8,-33)
 first=np.array([i for i,r in enumerate(calls)if r['utc'].startswith('18:39:55.')])
 last=np.array([i for i,r in enumerate(calls)if r['utc'].startswith('23:15:02.')])
 assert list(first)==[0,1,2,3] and list(last)==[79]
 assert list(freq[first])==[88,87,87,87] and freq[79]==219
 arrivals={(z['site'],z['cal']):{k:float(z[k])for k in ['x','y','h','kt','hdg']}for z in e.read(root/'longwidth/states.csv')}
 fits=[r for r in e.read(root/'longwidth/fit.csv')if r['mode']=='bend_speed']+e.read(root/'uniformfit/results.csv')
 full={(r['site'],r['wind'],r['model']):r for r in e.read(root/'allchannels/common.csv')}
 assert len(fits)==len(full)==153 and len(arrivals)==51
 e.tt=np.r_[t,e.finish];g=e.Grid(.5)
 rows=[]
 for r in fits:
  z=arrivals[(r['site'],r['cal'])];sr=full[(r['site'],r['cal'],r['mode'])]
  p=tuple(float(r[k])for k in ['turn','c0','c1','k0','k1','bend'])
  xx,yy=g.solve(z,p);x,y=xx[:-1],yy[:-1]
  assert np.linalg.norm(e.delta(xx[-1],yy[-1],z))<.1
  a,v,h=e.profile(t,z,p)
  yhat=e.frequency(t,x,y,h,v,a,b);assert max(abs(c.alt(t,x,y,h,v,a,b)-yhat))<.0001
  err=yhat-freq
  assert abs(err[t>0].mean()-float(r['f2314']))<1e-5
  for i in first:
   obs=np.r_[err[i],err[-1],[float(r[k])for k in ['f1941','f2041','f2141','f2241']],float(sr['f0011'])]
   d,post,mah=check(obs[None,:])
   rows.append(dict(model=r['mode'],wind=r['cal'],km=r['site'],early=calls[i]['utc'],early_error=err[i],late_error=err[-1],call_pair_max=max(abs(obs[:2])),call_means_max=max(abs(err[t<0].mean()),abs(err[t>0].mean())),all80_max=abs(err).max(),seven_max=abs(obs).max(),timing=int(sr['timing']),conditional_shift=d[0],conditional_sd=np.sqrt(post),penalty=mah[0]/2))
 e.write('results',rows)
 print('rows',len(rows))
 for model in ('bend_speed','timings','joint'):
  for i in first:
   s=[r for r in rows if r['model']==model and r['early']==calls[i]['utc']]
   assert len(s)==51
   print(model,i,'pair, mean, all80, seven, seven+timing',*[sum(r[k]<=7 for r in s)for k in ('call_pair_max','call_means_max','all80_max','seven_max')],sum(r['timing'] and r['seven_max']<=7 for r in s))
   if i==0:
    for k in ('early_error','late_error','conditional_shift','conditional_sd','penalty'):
     a=[r[k]for r in s];print(k,min(a),max(a))
    print('within-wind spreads',*[np.ptp([r['penalty']for r in s if r['wind']==w])for w in ('ERA5','R1','R2')])
if __name__=='__main__':run()
