from sweep import *
from counts import read
from scipy.optimize import minimize
def setclock():
 import evaluate
 evaluate.change=path.change=t.hms_to_sec(19,27,0)
def explore(q,limit,dt=1.):
 label=addcase(q['family'],q['hold'])
 m0,s0=q['mach'],q['steer']
 def point(x):return m0+.01*x[0],s0+x[1]
 def constraints(x):
  m,s=point(x)
  p=tail(label,.96,'early',dt,q['fl'],m,s)
  err=timing(p,B)-t.BTO_ARC_OBS_US[1:6]
  last=terminal(p)
  return np.r_[limit-.2-err,limit-.2+err,42.8-last['arc7_100_50'],42.8+last['arc7_80_95']]/30.
 res=minimize(lambda x:x[0],np.zeros(2),method='SLSQP',bounds=[(max(-2.5,(.78-m0)*100),min(.5,(.86-m0)*100)),(max(-3.,175-s0),min(3.,190-s0))],constraints=[dict(type='ineq',fun=constraints)],options={'ftol':1.e-7,'maxiter':25,'eps':1.e-5})
 m,s=point(res.x)
 y=assess(label,.96,'early',dt,q['fl'],m,s)
 return dict(id=int(q['id']),family=q['family'],hold=q['hold'],limit=limit,solver=int(res.success),passes=int(max(abs(y['arc'+str(i)])for i in range(5))<=limit and y['peak7']<=43),**y)
def run():
 setclock()
 results=[]
 for tm in [58]:
  for q in read('durations'):
   if q['rms26']>60:continue
   results.append(explore(q,tm))
   if len(results)%50==0:print(len(results),flush=True)
   prefix.cache_clear()
 wr('individual',results)
if __name__=='__main__':run()
