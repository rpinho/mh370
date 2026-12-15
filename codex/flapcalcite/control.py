from calc import *
import math,statistics as st
x=[]
for k,y in enumerate(years):
 rows=(raw/f'{y}.ascii').read_text().splitlines()
 assert rows[0]=='Dataset: '+info(y)[0] and len(rows)==52
 c=[float(t) for t in rows[1].split(',')[1:]]
 s=[];t=[];w=[]
 for line in rows[2:]:
  f,*q=line.split(',')
  lat=float(f.split('=')[-1][:-1])
  if -39<=lat<=-37:
   vals=[int(z) for z,lon in zip(q,c) if 89<=lon<=94]
   s.append(vals)
   for rawz in vals:
    if rawz==-32767:continue
    assert -32500<=rawz<=30000
    w.append(math.cos(math.radians(-37-(len(s)-.5)/24)))
    t.append(w[-1]*(rawz+32500)*2/1e6)
 assert (np.array(s)==A[k]).all()
 x.append(math.fsum(t)/math.fsum(w))
refs=x[:i]+x[i+1:];Z=(x[i]-st.mean(refs))/st.stdev(refs)
print('independent ASCII',len(x)*5760,'ideal estimate',x[i],'sample Z and rank',Z,sorted(x,reverse=True).index(x[i])+1)
assert abs(Z-summary('check',means())['Z'])<1e-11
assert np.isclose(Z,.555439212205,rtol=1e-9) and sorted(x,reverse=True).index(x[i])+1==9
# Certified extremes of a weighted mean after removing k cells with arbitrary positive weights
def extreme(v,w,k,sign):
 a=sign*v
 value=np.average(a,weights=w)
 for _ in range(30):
  e=w*(a-value)
  use=np.argpartition(e,k)[k:]
  updated=np.average(a[use],weights=w[use])
  if abs(value-updated)<1e-14:return sign*updated
  value=updated
 raise AssertionError
rng=np.random.default_rng(438)
from itertools import combinations
idx=np.array(list(combinations(range(7),5)));error=[]
for _ in range(4096):
 a=rng.normal(size=7);w=rng.uniform(.3,2,size=7)
 b=np.average(a[idx],axis=1,weights=w[idx])
 error.extend([abs(extreme(a,w,2,1)-max(b)),abs(extreme(a,w,2,-1)-min(b))])
assert max(error)<1e-12
print('extrema exhaustive tests',len(error),'worst abs',max(error))
for p in [.001,.01,.05,.1]:
 lo=[];hi=[]
 for m,v in zip(mask,meta):
  k=int(p*m.sum())
  lo.append(extreme(v[m],W[m],k,-1));hi.append(extreme(v[m],W[m],k,1))
 print('mask loss bound',p,'best to worst rank',1+sum(np.delete(lo,i)>hi[i]),1+sum(np.delete(hi,i)>lo[i]),'2014 interval',lo[i],hi[i])
n=4096
trials=np.empty((n,len(x)))
for j,(m,v) in enumerate(zip(mask,meta)):
 for t in range(0,n,128):
  wt=(rng.random((128,int(m.sum())))>.05)*W[m]
  trials[t:t+128,j]=(wt*v[m]).sum(1)/wt.sum(1)
ref=np.delete(trials,i,axis=1)
null=(trials[:,i]-ref.mean(1))/ref.std(1,ddof=1)
ranks=1+(ref>trials[:,i,None]).sum(1)
print('random 5% exclusions 4096 q025 q50 q975',np.round(np.quantile(null,[.025,.5,.975]),6),np.unique(ranks,return_counts=True))
shuffled=rng.permuted(trials,axis=1)
mu=shuffled.mean(1);sd=shuffled.std(axis=1,ddof=1)
s=shuffled.copy();s[:,i]=np.max(s,axis=1)+.5*sd
assert np.all(s[:,i]==s.max(1))
z=1+(shuffled>shuffled[:,i,None]).sum(1)
print('shuffled rank',z.mean(),'injections rank 1',n)
assert abs(z.mean()-11)<.35
