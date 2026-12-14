# Re-prove exclusion independently with one-way separation and fixed-width time cells.
from route import *
pts=np.array([[float(r['longitude']),float(r['latitude'])]for r in csv.DictReader(open('centroids.csv'))])
D=distance(pts,pts,G)
def bruteT():
 # Independent recurrence for paths with fixed first and last.
 from functools import lru_cache
 @lru_cache(None)
 def recur(i,j,mask):
  if not mask:return D[i,j]
  return min(D[i,k]+recur(k,j,mask^(1<<k))for k in range(len(D))if mask&(1<<k))
 return np.array([[recur(i,j,(1<<10)-1-(1<<i)-(1<<j))if i!=j else np.inf for j in range(10)]for i in range(10)])
T=bruteT();assert np.allclose(T,dp(D)[0])
rows=next(rows for k,rows in datasets()if k=='phase3')
R=distance(np.array([r[1:]for r in rows]),pts,G)
# For an event t within the hour, travel from the fix at time 0 is bounded by A(t-1/3),
# while travel to the fix at 1 is bounded by A(1-t). Optimize each separable one-way term
# on a uniform time grid, dropping duration constraint inside surviving cells.
def validate(acc,slack=0):
 v=15;duration=1/3;speed=v*1852/3600;tau=speed/acc/3600
 def cap(u):
  return np.where(u<=0,0,np.where(u>=tau,v*(u-tau/2),v*u**2/(2*tau)))
 def B(k,lo,hi):
  return np.maximum(0,np.maximum(R[k]-cap(hi-duration)[:,None],R[k+1]-cap(1-lo)[:,None])-slack)
 i,j=np.triu_indices(len(R)-1)
 q=(j-i>=32)&(j-i<=66);i,j=i[q],j[q]
 # optimistic coarse bound first
 z=np.zeros_like(i,dtype=float)
 a=B(i,z,z+1);b=B(j,z,z+1)
 s=np.minimum(65,j-i+1)-33-(a[:,:,None]+T+b[:,None,:]).min(axis=(1,2))/3.665
 sel=s>=0
 negatives=s[~sel].max()
 smax=-np.inf;w=4096
 # report upper bound on unpruned cells separately from excluded coarse cells
 def table(k):
  t=np.arange(w)/w
  return B(k,t,t+1/w)/3.665,t
 for x,y in zip(i[sel],j[sel]):
  p,u=table(x);q,t=table(y)
  latest=t+1/w
  # continuous launch in [u,u+dx] and recovery no later than that plus 65
  limit=np.minimum(w-1,((65+x-y)*w+np.arange(w)+1))
  use=limit>=0
  if not np.any(use):continue
  # omit negative slack when bounding from above
  cum=np.maximum.accumulate(latest[:,None]-q,axis=0)
  m=y-x-33+cum[limit[use]]-u[use,None]-(p[use,:,None]+T/3.665).min(axis=1)
  smax=max(smax,m.max())
 print('referee',acc,'uncertainty nm',slack,'coarse cells',len(i),'refined',sum(sel),'coarse negative',round(60*negatives,6),'refined spare min',round(60*smax,6))
 return smax
for a in [.03,.06,.1]:
 assert validate(a)<0
assert validate(1e6)>0
validate(.1,.3/1.852)
