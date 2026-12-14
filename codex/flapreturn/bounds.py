from sensitivity import *
from itertools import product
def limits(y,p):
 idx=np.flatnonzero(y<0)
 z=idx[np.argsort(p[idx])]
 vals=[]
 for a in [z,z[::-1]]:
  u=np.maximum(y,0)
  vals.append(auc(u,p))
  for i in a:
   u[i]=1
   vals.append(auc(u,p))
 return min(vals),max(vals)
def loss(y,p,q):
 # exact sum over adversarial labels for difference Brier(p)-Brier(q)
 d0=(p*p-q*q);d1=d0-2*(p-q)
 a=np.where(y<0,np.minimum(d0,d1),np.where(y==0,d0,d1))
 b=np.where(y<0,np.maximum(d0,d1),np.where(y==0,d0,d1))
 return a.mean(),b.mean()
def tests():
 rng=np.random.default_rng(7125)
 for _ in range(120):
  n=12;y=rng.permutation(np.tile([-1,0,1],4));p=rng.integers(0,8,n)/8;q=rng.uniform(0,1,n)
  a=[];b=[]
  for v in product([0,1],repeat=4):
   x=y.copy();x[y<0]=v
   a.append(auc(x,p));b.append(((p-x)**2-(q-x)**2).mean())
  assert np.allclose(limits(y,p),[min(a),max(a)])and np.allclose(loss(y,p,q),[min(b),max(b)])
def run():
 tests();P=read('pred');out=[]
 for task in ['L0','L1','L2','day']:
  rows=[r for r in P if r['site']in primary and r['mode']=='forward' and r['task']==task]
  y=avg(rows,'y');p=avg(rows,'motion');q=avg(rows,'shore')
  a,b=limits(y,p);c,d=limits(y,q);e,f=loss(y,p,q)
  out.append(dict(task=task,unknown=sum(y<0),motion_min=a,motion_max=b,shore_min=c,shore_max=d,brier_diff_min=e,brier_diff_max=f))
 save('bounds',out)
if __name__=='__main__':run()
