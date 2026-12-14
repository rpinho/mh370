from pathlib import Path
import itertools,datetime as dt,hashlib,csv,json,numpy as np
from pyproj import Geod
assert __debug__
G=Geod(ellps='WGS84');H=Geod(a=6371008.8,f=0)
def distance(a,b,g):
 x,y=np.broadcast_arrays(a[...,None,0],b[...,0]);z,w=np.broadcast_arrays(a[...,None,1],b[...,1])
 return g.inv(x.copy(),z.copy(),y.copy(),w.copy())[2]/1852
def dp(D):
 # all starts -> each end for each subset
 n=len(D);best=np.full((1<<n,n,n),np.inf);prev=np.full(best.shape,-1,dtype=int)
 for j in range(n):best[1<<j,j,j]=0
 for mask in range(1,1<<n):
  for j in range(n):
   r=mask^(1<<j)
   if r and r<mask:
    c=best[r]+D[:,j]
    best[mask,:,j]=np.min(c,axis=1)
    prev[mask,:,j]=np.argmin(c,axis=1)
 def order(i,j):
  path=[];mask=(1<<n)-1
  while mask:
   path.append(j);prior=prev[mask,i,j];mask^=1<<j;j=int(prior)
  assert sorted(path)==list(range(n)) and path[-1]==i
  return path[::-1]
 return best[-1],order
def test():
 rng=np.random.default_rng(8364)
 # 4096 random incoming/outgoing terms with exact exhaustive enumeration
 pos=rng.uniform(0,20,(6,2));D=np.linalg.norm(pos[:,None]-pos[None,:],axis=2)
 T,order=dp(D)
 dirs=np.array(list(itertools.permutations(range(6))))
 cost=D[dirs[:,:-1],dirs[:,1:]].sum(axis=1)
 a,b=rng.random((2,4096,6))*30
 truth=np.min(a[:,dirs[:,0]]+cost+b[:,dirs[:,-1]],axis=1)
 z=(a[:,:,None]+T+b[:,None,:]).min(axis=(1,2))
 assert abs(z-truth).max()<1e-10
 assert ((z+1e-4)>truth).all() and ((z-1e-4)<truth).all()
 for i,j in itertools.permutations(range(6),2):
  path=order(i,j);assert abs(sum(D[k,l]for k,l in zip(path,path[1:]))-T[i,j])<1e-9
 shuffled=a[rng.permutation(len(a))]
 print('oracle and time perturbations',len(z),'shuffled equal',int((abs(truth-(shuffled[:,:,None]+T+b[:,None,:]).min(axis=(1,2)))<1e-8).sum()))
def load(k):
 src=Path('../../fix21/raw/current.js')if k=='tracking'else Path('../../surveyinfill/src/data')/(k+'.js')
 s=src.read_text()
 raw=next(iter(json.loads(s[s.index('{'):s.rindex('}')+1])['data'].values()))
 print(k,hashlib.sha256(src.read_bytes()).hexdigest())
 return [(dt.datetime.strptime(t,'%Y-%m-%d %H:%MZ'),x,y)for t,y,x,*_ in raw]
def datasets():
 for k in ['sc1','sc2','sc3','sc4','phase1','phase2','phase3','tracking']:
  rows=load(k)
  if k=='phase2':
   yield 'March-before',[r for r in rows if str(r[0].date())<'2025-03-25']
   rows=[r for r in rows if '2025-03-25'<=str(r[0].date())<='2025-03-28']
  if k=='phase3':rows=[r for r in rows if '2025-12-31'<=str(r[0].date())<='2026-01-23']
  if k=='tracking':rows=[r for r in rows if '2026-12-01'<=str(r[0].date())]
  yield k,rows
def run():
 test()
 pts=np.array([[float(r['longitude']),float(r['latitude'])]for r in csv.DictReader(open('centroids.csv'))])
 assert len(pts)==10
 cases=list(datasets())
 with open('routes.csv','w')as f:
  out=csv.writer(f);out.writerow('model period cap lifetime endpoint_pairs feasible0 feasible1 feasible3 feasible6 max_hours_each reachable_singly launch end order distance_nm'.split())
  for label,g in [('ellipsoid',G),('sphere',H)]:
   D=distance(pts,pts,g);T,order=dp(D)
   print(label,'shortest nm',T.min())
   for k,rows in cases:
    pos=np.array([r[1:]for r in rows]);step=.5 if k=='tracking'else 1.
    t=np.array([(r[0]-rows[0][0]).total_seconds()/3600 for r in rows]);assert np.all(np.diff(t)>0)
    v=g.inv(*pos[:-1].T,*pos[1:].T)[2]/1852/np.diff(t)
    bad=(v>20)|(np.diff(t)!=step)
    group=np.r_[0,bad.cumsum()]
    print(label,k,len(t),'gaps',sum(np.diff(t)!=step),'speed outliers',sum(v>20))
    R=distance(pos,pts,g);R2=(R[:,:,None]+T).min(axis=1)
    i,j=np.triu_indices(len(t),1);h=t[j]-t[i]
    use=(group[i]==group[j])&(h>3)&(h<=76)
    i=i[use];j=j[use];h=h[use]
    duration=3+(R2[i]+R[j]).min(axis=1)/3.665
    single=3+(R[i]+R[j])/3.665
    prior=np.r_[np.inf,np.where(bad,np.inf,v)]
    for cap in [3,5,20]:
     for life in [60,65,76]:
      mask=(h<=life)&(prior[i]<=cap)&(prior[j]<=cap)
      ids=np.flatnonzero(mask)
      if not len(ids):
       out.writerow([label,k,cap,life,0]+['']*10);continue
      spare=(h-duration)/len(pts);best=ids[spare[ids].argmax()]
      a,b=i[best],j[best];x=R[a,:,None]+T+R[b,None,:]
      m,n=np.unravel_index(x.argmin(),x.shape)
      visit=order(int(m),int(n))
      p=[pos[a]]+[pts[z]for z in visit]+[pos[b]]
      nm=sum(g.inv(*u,*w)[2]/1852 for u,w in zip(p,p[1:]))
      assert abs(nm-x.min())<1e-7 and abs(duration[best]-3-nm/3.665)<1e-7
      out.writerow([label,k,cap,life,len(ids),*[int(sum(spare[ids]>=z))for z in [0,1,3,6]],round(float(spare[best]),4),int(np.any(h[ids,None]>=single[ids]+6,axis=0).sum()),rows[a][0],rows[b][0],'-'.join(map(str,visit)),round(nm,4)])
if __name__=='__main__':run()
