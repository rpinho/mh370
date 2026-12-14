from metrics import *
from collections import defaultdict
def test():
 rng=np.random.default_rng(133651)
 n=4096
 # Two simultaneous IDs per pair of intervals, injected mid-interval deflection with known signed amplitude
 starts=rng.uniform([54.5,-22.5],[58.5,-18.5],(n,2));v=rng.normal(size=(n,2))*.08
 delt=rng.choice([-1,1],size=n)*rng.uniform(.001,.012,n)
 def row(a):return dict(x=a[0],y=a[1])
 ds={(i,6*j):row(a+v[i]*j)for i,a in enumerate(starts)for j in [0,1]}
 posmid=np.array([interp(ds,(i,3))for i in range(n)])
 literal=(starts+v*.5)
 assert np.allclose(posmid,literal,rtol=0,atol=1e-12)
 obs=literal.copy();obs[:,1]+=delt
 delta=obs-posmid
 assert np.allclose(delta[:,1],delt,rtol=0,atol=1e-12) and np.all(np.sign(delta[:,1])==np.sign(delt))
 perm=rng.permutation(n)
 false=obs-posmid[perm]
 close=(np.linalg.norm(false-delta,axis=1)<.0001)
 assert not np.any(close&(perm!=np.arange(n)))
 for i in range(n):del ds[i,6]
 assert all(interp(ds,(i,3))is None and interp(ds,(i,-1))is None and interp(ds,(i,0))is not None for i in range(n))
 print('Injected tracks',n,'incorrect cross-match acceptances',sum(close&(perm!=np.arange(n))),'missing bracket accepted 0')
 # ECEF versus independent dense all-point geodesic minimum. Sphere-only lookup can select wrong side of a promontory.
 sh=shores()
 for name,s in sh.items():
  j=rng.integers(0,len(s.dense),n)
  a=s.dense[j]
  b=np.array(geo.fwd(*a.T,rng.uniform(-180,180,n),rng.uniform(200,50000,n))[:2]).T
  err=s.verify(b)*1000
  assert max(err)<10.5 and s.km(np.array([s.center]))[0]<0
  print(name,'4096 coast positions, max discrepancy in metres',max(err))
 # Independent bracketing through per-track searchsorted, on the raw products
 h,f,ha,fa,_=fetchall();a=defaultdict(list);b=defaultdict(list)
 for (i,t),r in h.items():a[i].append(t)
 for (i,t),r in fa.items():b[i].append(t)
 good=0
 for i,times in a.items():
  known=np.sort(b[i]);xy0=np.array([xy(fa[i,q])for q in known])
  for t in times:
   j=known.searchsorted(t)
   pred=interp(fa,(i,t))
   if j<len(known)and known[j]==t:r=xy0[j]
   elif 0<j<len(known) and known[j]-known[j-1]==6:
    r=(xy0[j]*(t-known[j-1])+xy0[j-1]*(known[j]-t))/6
   else:assert pred is None;continue
   assert np.max(np.abs(pred-r))<1e-11
   good+=1
 assert good==10680 and len(h)==10681
 print('Independent interpolation check',good,'matched')
 # Argos gap diagnostic: one interval coded with the same value at two different hours cannot be 248 s long.
 seq=[ha[133651,stamp(f'2014-09-19T0{i}:00Z')]for i in [3,4]]
 assert seq[0]['gap']==seq[1]['gap'] and seq[0]['gap']<3600
 # Estimate the conditional spread when a resolving hour is omitted at the closest encounter.
 id=133651;t=stamp('2014-09-19T04:00Z')
 p=xy(h[id,t]);x=(xy(h[id,t-1])+xy(h[id,t+1]))/2
 print('Réunion hourly/leave-04-out coast km',sh['R'].km(np.array([p,x])),'offset',dist(x,p))
 # Compare original hourly and six-hour product an hour at a time, with and without rounding
 keys=[k for k in h if k in fa];p=np.array([xy(h[k])for k in keys]);q=np.array([xy(fa[k])for k in keys])
 printrow('Hourly rounded to .001° at six-hour epochs',dist(np.round(p,3),q))
 # Timestamp shuffle, hold each drifter's identity and avoid accidental same-time matches
 scr=[]
 for i in a:
  ix=np.flatnonzero(np.array([j==i for j,t in keys]))
  if len(ix)>1:
   ii=rng.choice(ix,n)
   jj=ix[(ix.searchsorted(ii)+rng.integers(1,len(ix),n))%len(ix)]
   scr.extend(dist(p[ii],q[jj]))
 printrow('Within-ID time scramble',scr);assert np.median(scr)>20
if __name__=='__main__':test()
