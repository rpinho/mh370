from measure import *
from shapely import Polygon,prepare,contains_xy
def synthetic():
 rng=np.random.default_rng(831973);n=8192
 sub=west[(west[:,0]<120)&(west[:,1]<-21)&(west[:,1]>-34)]
 q=sub[rng.integers(len(sub),size=n)]
 inj=np.stack(earth.fwd(*q.T,rng.uniform(0,360,n),rng.uniform(0,49950,n))[:2],-1)
 assert np.all(score(inj)<=50)
 neg=np.stack([rng.uniform(110,111.5,n),rng.uniform(-36,-18,n)],-1)
 assert np.all(score(neg)>50)
 # measure ODE precision for isolated shore point 50km west of westernmost
 v=west[west[:,0].argmin()]; p=np.tile(v,(n,1))
 delta=rng.uniform(49995,50005,n)
 z=np.stack(earth.fwd(*p.T,np.full(n,270.),delta)[:2],-1)
 err=np.abs(score(z)-delta/1000)
 assert err.max()<.0002 and np.array_equal(score(z)<=50,delta<=50000)
 assert np.max(abs(exact(z)-delta/1000))<1e-7
 print(n,'each known near, offshore negatives, westernmost longitude ±5 m passed.')
def analyze():
 rows=[];rng=np.random.default_rng(8493)
 coast=Polygon(west);prepare(coast)
 sets=list(csv.DictReader(open("results.csv")))
 for file in sorted(data.glob('*.npz')):
  q=np.load(file);w=q['west'];e=q['end']
  m=w[:,0]<=1080
  w=w[m];p=w[:,2:].astype(float)
  # Independent close test, own threshold refinement only at 50 km
  d=T.query(xyz(p),distance_upper_bound=50.01)[0]
  k=np.where(abs(d-50)<.004)[0]
  if len(k)>0:d[k]=exact(p[k])
  hits=w[d<=50];order=np.lexsort((hits[:,0],hits[:,1]));hits=hits[order]
  unique,i=np.unique(hits[:,1].astype(int),return_index=True);t=hits[i,0]
  first=hits[i,2:]
  interior=contains_xy(coast,*first.T)
  early=(e[:,2]<270)&(e[:,3]!=0)
  phase=[np.unique(hits[hits[:,0]%4==j,1]).astype(int) for j in range(4)]
  # 4096 shuffled labels per scenario, controls on assignment and group imbalance, no inferential claim
  fake=rng.multivariate_hypergeometric(np.full(9,2048),len(unique),size=4096)
  observed=np.bincount(unique//2048,minlength=9)
  assert np.all(fake.sum(1)==observed.sum())
  for group in range(9):
   sel=(unique//2048==group)
   org=next(r for r in sets if r['scenario']==file.stem and int(r['group'])==group)
   assert int(org['hit50'])==int(sel.sum())
   count=int(sel.sum());censor=int(org['exit_nohit'])+int(org['dry_nohit'])
   rs=dict(scenario=file.stem,group=group,hits=count,inside_first=int((sel&interior).sum()),by_d270_only=int((sel&(t==1080)).sum()),early_stopped_hit=int((sel&early[unique]).sum()),lower=count,plus_unresolved=count+censor,permuted_min=int(fake[:,group].min()),permuted_max=int(fake[:,group].max()))
   for k,l in enumerate(phase):rs[f'phase{k}']=np.count_nonzero(l//2048==group)
   assert rs['phase0']==int(org['daily'])
   rows.append(rs)
 save('stops',rows)
if __name__=='__main__':synthetic();analyze()
