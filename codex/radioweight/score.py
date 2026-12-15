from pathlib import Path
import numpy as np,os,sys
root=Path(os.environ['MH_ROOT']).resolve()
sys.path[:0]=[str(root/'twocalls'),str(root/'earlierarc')]
import earlier as e
from compare import stamp,alt
def scalar(r,tau=25.):
 k=r.shape[-1]
 m=np.mean(r,axis=-1)
 return ((np.square(r-m[...,None]).sum(axis=-1)/49)+(m*m*k)/(49+k*tau**2))/2
def matrix(r):
 k=r.shape[-1]
 c=49*np.eye(k)+625
 return np.sum(np.square(np.linalg.solve(np.linalg.cholesky(c),r.T)),axis=0)/2
def integrate(r):
 from scipy.integrate import quad
 k=len(r)
 def prob(b):return np.exp(-np.sum((r+b)**2)/98-b**2/1250)
 q=quad(prob,-160,160,epsabs=1.e-14,epsrel=1.e-12)[0]
 return -np.log(q/np.sqrt(2*np.pi/(1/625+k/49)))
def controls():
 rng=np.random.default_rng(975);N=4096
 for k in [5,7]:
  shift=rng.normal(0,25,(N,1));z=shift+rng.normal(0,7,(N,k))
  assert max(abs(matrix(z)-scalar(z)))<1.e-10
  assert abs(np.mean(2*scalar(z))-k)<.25
  assert abs(np.std(2*scalar(z))-np.sqrt(2*k))<.22
  scrambled=np.stack([rng.permutation(a) for a in z.T],axis=1)
  assert scalar(scrambled).mean()>scalar(z).mean()*6
  assert (scalar(z+np.arange(k)*300)>1000).all()
  assert np.max(abs(scalar(np.repeat(shift,k,axis=1))*2*(49+k*625)-shift[:,0]**2*k))<1.e-8
  print(k,N,'controls',scalar(z).mean(),scalar(scrambled).mean())
def run():
 controls()
 calls=e.read(root/'twocalls/calls.csv')
 obs=np.array([float(c['hz'])for c in calls])
 t=np.array([stamp(c['utc'])for c in calls])
 early=(t<0)
 idx=[abs(t-stamp(x)).argmin()for x in ['18:39:55.000','23:15:02.000']]
 assert idx==[0,79] and obs[idx].tolist()==[88,219]
 e.tt=np.r_[t,e.tobs,e.finish];g=e.Grid(.5)
 records=e.read(root/'longwidth/fit.csv')+e.read(root/'uniformfit/results.csv')
 arr={(z['site'],z['cal']):{k:float(z[k])for k in ['x','y','h','kt','hdg']}for z in e.read(root/'longwidth/states.csv')}
 terminal={(a['site'],a['wind'],a['model']):a for a in e.read(root/'allchannels/common.csv')}
 out=[]
 for r in records:
  m=r['mode']
  if m not in ['timings','bend_speed','joint']:continue
  k=r['site'],r['cal'];z=arr[k];p=tuple(float(r[q])for q in ['turn','c0','c1','k0','k1','bend'])
  x,y=g.solve(z,p);a,v,h=e.profile(e.tt,z,p)
  err=alt(e.tt,x,y,h,v,a,np.r_[np.where(early,8,-33),e.cor,-38])-np.r_[obs,e.tone,252.]
  assert abs(err[-1]-float(terminal[(*k,m)]['f0011']))<.0001
  assert abs(err[80:84]-[float(r['f'+s])for s in ['1941','2041','2141','2241']]).max()<.0001
  base=err[80:];primary=np.r_[err[idx],base];aver=np.r_[err[:51].mean(),err[51:80].mean(),base]
  test=float(scalar(primary));check=integrate(primary)
  assert abs(test-check)<1.e-9 and abs(test-matrix(primary))<1.e-9
  out.append(dict(site=k[0],weather=k[1],family=m,seven=test,quad=check,nominal=scalar(primary,0.),means=scalar(aver),no_calls=scalar(base),early=primary[0],late=primary[1],worst=max(abs(primary))))
 assert len(out)==153
 e.write('cost',out)
 summary=[]
 for m in ('timings','bend_speed','joint'):
  for w in ('ERA5','R1','R2'):
   a=sorted([r for r in out if r['weather']==w and r['family']==m],key=lambda r:int(r['site']))
   assert [int(r['site'])for r in a]==list(range(-40,41,5))
   for k in ('seven','nominal','means','no_calls'):
    c=np.array([r[k]for r in a]);d=np.ptp(c)
    summary.append(dict(family=m,weather=w,score=k,delta=d,ratio=np.exp(d),plus_vs_minus=np.exp(c[0]-c[-1])))
    if k=='seven':print(summary[-1])
 e.write('summary',summary)
if __name__=='__main__':run()
