import numpy as np,csv,hashlib,json
from pathlib import Path
rows=list(csv.DictReader(open('points.csv')))
days=np.array([int(z['day']) for z in rows])
def read(k):return np.array([list(map(float,z[k].split())) if z[k]!='.' else [np.nan]*2 for z in rows])
pos=np.load('../positions.npy',mmap_mode='r')
def pix(p):return (p-[50,-5])*[11.85,-11.85]+[140,116]
x=pix(pos[:,2*days])
scores=np.loadtxt('../../marksstref/usf/DTWscore_fromFeb25.csv',delimiter=',',skiprows=1)
ids=scores[:5,0].astype(int)-1
rng=np.random.default_rng(771531)
def rmse(z):return np.sqrt((z*z).sum(-1).mean(-1))
idx=rng.choice(len(x),8192,replace=False)
signal=x[idx[:4096]]; jitter=signal+rng.uniform(-3,3,signal.shape)
assert np.max(rmse(signal-jitter))<5
other=rmse(x[idx[4096:]]-jitter)
rand=rmse(rng.permuted(jitter,axis=1) - signal)
print('positive hits',sum(rmse(signal-jitter)<=5),'random and time-scrambled hits',sum(other<=5),sum(rand<=5))
assert np.isfinite(x).all() and (other<=5).sum()<10 and (rand<=5).sum()<10
# Only reasonably visible markers. Omit early blended markers plus an orange-purple overlap.
skip={'blue':[0,15,30,45,60],'green':[0,60],'purple':[0,45,75,120],'orange':[120],'red':[0]}
with open('fit.csv','w')as fd:
 w=csv.writer(fd,lineterminator='\n');w.writerow('color n best_named best_id best_rms train_id train_rms holdout_rms best_max_3d min_misses_10px_3d'.split())
 for k in list(rows[0])[1:]:
  t=read(k)
  ok=np.isfinite(t[:,0])&~np.isin(days,skip[k])
  tr=ok&(days<=105);te=ok&(days>105)
  assert te.sum()>=3 and tr.sum()>=3
  err=rmse(x[:,ok]-t[ok]);train=rmse(x[:,tr]-t[tr]);sel=train.argmin()
  results=[]
  for j in np.flatnonzero(ok):
   times=2*days[j]+np.arange(-6,7);times=times[(times>=0)&(times<=308)]
   results.append(np.linalg.norm(pix(pos[:,times])-t[j],axis=2).min(axis=1))
  d=np.stack(results,axis=1)
  z=[k,ok.sum(),err[ids].min(),err.argmin()+1,err.min(),sel+1,train[sel],rmse(x[sel,te]-t[te]),d.max(1).min(),(d>10).sum(1).min()]
  w.writerow([round(float(u),4) if isinstance(u,np.floating)else u for u in z])
