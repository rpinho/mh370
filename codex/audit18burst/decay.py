"""Post hoc robustness checks. Keep all flight settings fixed. Anchor each exponential exactly to the acknowledgement."""
from frozen import *
from scipy.optimize import minimize_scalar
def interval(y,d,A,w):
 # Require -w-y <= A exp(-d/tau) <= w-y.
 lo,hi=0.,np.inf
 for f,dt in zip(y,d):
  if f>=w or -f-w>=A:return np.inf,0
  if f< -w:lo=max(lo,dt/np.log(A/(-f-w)))
  if w-f<A:hi=min(hi,dt/np.log(A/(w-f)))
 return lo,hi
def run_decay():
 rows=read('epochs');out=[]
 for i in range(0,len(rows),8):
  a=rows[i:i+8];tag={k:a[0][k]for k in ('id','kind','height')}
  x=np.array([q['residual_hz']for q in a])
  use=[2,3,4,5,7];d=etime[use]-etime[1]
  for bias in [0,-1,1,-3,3]:
   A=-x[1]-bias;y=x[use]+bias
   def err(tau):return y+A*np.exp(-d/tau)
   train=minimize_scalar(lambda t:np.sum(err(t)[:3]**2),bounds=(15,100),method='bounded')
   best=minimize_scalar(lambda t:np.max(abs(err(t))),bounds=(15,100),method='bounded')
   for w in [5,7,12]:
    lo,hi=interval(y,d,A,w);L,H=interval(y[:3],d[:3],A,w)
    assert L<H
    assert (lo<=hi)==(best.fun<=w)
    if lo<=hi:
     assert abs(max(abs(err(lo)))-w)<1e-6 and abs(max(abs(err(hi)))-w)<1e-6
    out.append(dict(**tag,bias=bias,width=w,train_lo=L,train_hi=H,last_low=err(L)[-1],last_high=err(H)[-1],joint_lo=lo,joint_hi=hi,possible=int(lo<=hi),best_possible=best.fun,tau_train=train.x,first_test=err(train.x)[-2],last_test=err(train.x)[-1],final_at54=err(54.2)[-1]))
 wr('decay',out)
 for q in out:
  if q['bias']==0 and q['width']==7 and q['id']in [144,432]:
   print(q['id'],q['height'],*np.round(list(q.values())[5:],3))
 test=read('verification')
 for v in test:
  assert v['max_us']<1e-5 and v['max_hz']<1.e-4 and v['step_hz']<1.e-3
  if v['height']=='native':assert v['stored_us']<.001 and v['stored_hz']<.0001
 for q in read('summary'):
  assert q['lower']>0 and q['lower']<q['upper']
  assert (q['all58_lo']<=q['all58_hi'])==(q['kind']=='direct')
if __name__=='__main__':run_decay()
