import optimize as o,verify as v
from fit import *
def bump2(t):
 return bump(t,-10.,T,50.)
def ext(t,end):
 a=shapes(t,end)
 val,rate=bump2(t)
 return np.concatenate([a,np.stack([val,rate,np.zeros_like(t)],axis=1)[:,:,None]*d],axis=2)
def ext2(x,end):
 f=independent0(x[:-1],end)
 def p(t):
  a,u,b=f(t)
  if not -10<t<50:return a,u,b
  l,r,h=(-10.,T,1) if t<T else (T,50.,-1)
  z=(t-l)/(r-l)
  return a+x[-1]*d*((1-h)/2+h*z*z*(3-2*z)),u+x[-1]*d*h*6*z*(1-z)/(r-l),b
 return p
independent0=v.independent
o.shapes=ext;v.shapes=ext;v.independent=ext2
def solve(req):
 f,free=req
 @lru_cache(4000)
 def run(z):
  return trial(np.array(z[:8]),501,step=.45,mix=z[-1])
 def get(x):return run(tuple(x))
 lim=[3.,3.,3.,3.,3.,3.,3.,3.]
 start=np.zeros(9);start[-1]=f;start[3]=-.245-3.25*f;start[6]=.28+f;start[7]=-1.15*f
 bounds=list(zip(-np.array(lim),lim))+[(0,1)if free else(f,f)]
 def eq(x):return get(x)[[0,2]]/1000
 def crit(x):return (get(x)[1]/10000)**2+1.e-9*(x@x)
 m=minimize(crit,start,method='SLSQP',bounds=bounds,constraints=[dict(type='eq',fun=eq),dict(type='ineq',fun=lambda x:constraints(get(x)))],options=dict(maxiter=140,ftol=1e-10,eps=2.e-5))
 x=m.x
 if abs(get(x)[1])<15 and free:
  def terminal(w):
   z=x.copy();z[[3,6,8]]=w
   return get(z)[:3]
  h=root(terminal,x[[3,6,8]])
  if h.success and 0<=h.x[-1]<=1:x[[3,6,8]]=h.x
 y=trial(x[:8],501,step=.125,mix=x[-1])
 print('new',req,m.message,np.round(x,5),np.round(y[:3],3),np.round(constraints(y),4),flush=True)
 return dict(case=str(f)+('free' if free else 'fixed'),status=str(m.message),end=501,x=x[:8].tolist(),mix=x[8],res=y.tolist())
if __name__=='__main__':
 checks()
 rng=np.random.default_rng(2470)
 t=rng.uniform(-120,501,4096)
 x=np.arange(1,9)*.193
 a=ext(t,501)@np.r_[1.,x];b=np.array([ext2(x,501)(i)for i in t])
 assert abs(a-b).max()<1e-10
 assert abs(bump2(T)[0]-1)<1e-11
 with ProcessPoolExecutor(3) as pool:
  rows=list(pool.map(solve,[(0.,False),(.15,True),(.65,True),(1.,False),(1.,True)]))
  json.dump(rows,open('extended.json','w'),indent=2)
  newchecks(rows)
  results=list(pool.map(verify_one,[(r,p,e)for r in rows for p in ['R1','R2']for e in ['air','ground']]))
 write('extended.csv',results)
