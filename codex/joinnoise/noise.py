import os,sys
from pathlib import Path
import numpy as np
base=Path(os.environ['MH_ROOT']).resolve()
sys.path.insert(0,str(base/'earlierarc'))
import earlier as e
def key(r):return (r['site'],r['cal'])
def fetch(s):return e.read(base/'longwidth'/(s+'.csv'))
zs={key(r):{k:float(r[k])for k in ['x','y','h','kt','hdg']}for r in fetch('states')}
fits=[r for r in fetch('fit')if r['mode']=='bend_speed']
omits={(key(r),int(r['omit'])):float(r['held'])for r in fetch('hold')}
rng=np.random.default_rng(18754);N=4096
cases={'small':rng.uniform(-10,10,(N,4)),'bounded':rng.uniform(-29,29,(N,4)),'normal':rng.normal(0,29,(N,4)),'common':np.tile(rng.uniform(-29,29,(N,1)),4)}
grid=e.Grid(2.)
def output(p,z,g=grid):
 x,y=g.solve(z,(*p,7200.))
 return np.r_[e.timing(e.tobs,x[2:6],y[2:6],10700.),e.delta(x[-1],y[-1],z)]
def contrast(p,z,h):
 steps=np.diag(np.array([200.,5,5,30,30])*h)
 A=np.stack([(output(p+j,z)-output(p-j,z))/(2*h)for j in steps],axis=1)
 B=A[:4]@np.linalg.svd(A[4:])[2][2:].T
 q,s,_=np.linalg.svd(B)
 n=q[:,3];n*=np.sign(n[0])
 assert np.linalg.matrix_rank(A[4:])==2 and s[-1]>1 and min(abs(n))>.01
 return n,B
def noise(n,B):
 # Fitted changes keeping endpoints fixed should vanish in the contrast.
 jumps=rng.normal(0,.04,(N,3))@B.T
 assert max(abs(jumps@n))<1e-8 and sum(abs(jumps[rng.permutation(N),0]*n[0]+jumps[:,1:]@n[1:])<1e-8)<10
 idx=np.arange(N)%4;gross=jumps.copy();gross[np.arange(N),idx]+=800/abs(n[idx])
 assert min(abs(gross@n))>799.99
 out={}
 for name,Y in cases.items():
  pred=-(Y@n)[:,None]/n
  for i in range(4):
   take=np.arange(4)!=i
   coef=np.linalg.solve(B[take],(Y+jumps)[:,take].T)
   assert np.max(abs(coef.T@B[i]-(Y+jumps)[:,i]-pred[:,i]))<1e-8
  fail=abs(pred)>29
  for k,z in [('any',fail.any(axis=1)),('all',fail.all(axis=1)),('each',fail)]:
   out[name+'_'+k]=round(z.mean(),7)
 return out
def go():
 stats=[];data=[]
 for r in fits:
  z=zs[key(r)];p=np.array([float(r[k])for k in ['turn','c0','c1','k0','k1']])
  n,B=contrast(p,z,.0002)
  dif=max(abs(n-contrast(p,z,.0001)[0]));assert dif<1e-5
  s=noise(n,B)
  stats.append(dict(site=r['site'],wind=r['cal'],diff=dif,**s))
  data.append((r,z,p,n))
 print('synthetic tests',len(stats),flush=True)
 e.write('noise',stats)
 desc=[]
 for r,z,p,n in data:
  y=np.array([float(r['t'+k])for k in ('1941','2041','2141','2241')])
  real=np.array([omits[key(r),i]for i in range(4)])
  pred=y@n/n
  desc.append(dict(site=r['site'],wind=r['cal'],contrast=abs(y@n),max_projection_error=max(abs(pred-real)),maximum_multiple=max(1/abs(n)),min_turn_margin=min(p[0]+1784,-1322-p[0]),**{'n'+str(i):b for i,b in enumerate(n)}))
 e.write('linear',desc)
 # Independent nonlinear refit from synthetic times at the central ERA5 trajectory.
 r,z,p,n=next(j for j in data if key(j[0])==('0','ERA5'))
 true=output(p,z,e.Grid(.5))[:4];observed=e.delays;results=[]
 for name,Y in {'zero':np.zeros((1,4)),**cases}.items():
  for j,b in enumerate(Y[:8]):
   e.delays=true+b
   for i in range(4):
    q,res=e.fit(z,'bend_speed',omit=i)
    residual=output(q[:5],z,e.Grid(.5))
    calc=residual[i]-e.delays[i];pred=-(b@n)/n[i]
    results.append(dict(name=name,draw=j,omit=i,nonlinear=calc,linear=pred,difference=abs(pred-calc),miss_m=np.linalg.norm(residual[4:]),turn_margin=min(q[0]+1784,-1322-q[0])))
 e.delays=observed
 e.write('cross',results)
 for a in [stats,desc,results]:
  for k,v in a[0].items():
   if isinstance(v,str):continue
   print(k,np.round(np.percentile([x[k]for x in a],[0,50,100]),6))
if __name__=='__main__':go()
