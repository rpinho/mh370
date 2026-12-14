"""Read-only join of blind certificate rows to unblinded recovery-family descendants."""
import os,sys,csv
from pathlib import Path
from hashlib import sha256
import numpy as np
from scipy.special import ndtr
from scipy.spatial import cKDTree
from pyproj import Geod
here=Path.cwd()
old=Path('../../markchord/src').resolve()
gridroot=Path('../../markgrid/src').resolve()
sys.path[:0]=[str(old),str(gridroot)]
import run as c
os.chdir(gridroot)
import grid as g
os.chdir(here)
for pair in (gridroot/'INPUTS.sha256').read_text().splitlines():
 digest,k=pair.split()
 assert sha256((gridroot/k).read_bytes()).hexdigest()==digest
wgs=Geod(ellps='WGS84')
def save(file,rows):
 with open(file+'.csv','w') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
  w.writeheader()
  w.writerows(rows)
def top(grid):
 return np.column_stack(np.unravel_index(np.argsort(grid.ravel())[::-1][:10],grid.shape))
ref=top(g.blocks(g.grid['post_base']))
assert tuple(ref[0])==(61,14)
def center(i,j):
 return g.y[i*5+2,j*5+2],g.x[i*5+2,j*5+2]
cy,cx=center(*ref[0])
a,b=[np.load(gridroot/f'seeds/s0_{i}.npz')for i in range(2)]
N=len(b['f'])
K=len(a['f'])
family=np.r_[a['f'],100000+b['f']]
rec=np.arange(K+N)>=K
root=family==135624
assert (K,N,root.sum())==(2822,2907,432)
lat,lon,chi=[np.r_[a[k],b[k]]for k in ('end_lat','end_lon','chi2_red')]
coord=np.loadtxt(old/'certificates.csv',delimiter=',',skiprows=1)
assert np.array_equal(coord[:,0],np.arange(N))
assert np.max(abs(b['p'][:,-1]-coord[:,3]))<1e-8
assert np.max(abs(c.target-coord[:,1]))<1e-8 and np.max(abs(c.loss-coord[:,2]))<1e-8
assert np.array_equal(c.p,b['p'])
assert np.allclose(np.r_[a['f'],b['f']],np.r_[np.load(gridroot/'class2a_full_glide.npz')['f'],np.load(gridroot/'class2b_rec_glide.npz')['f']])
weights=g.normal(np.exp(np.maximum(-6*(chi-chi.min()),-30)))
def gaussian(edges,values):
 # Difference on the appropriate tail. Direct CDF subtraction rounds to zero near +9 sigma.
 t=(edges[:,None]-values)/3
 u=np.where(t[:-1]>0,ndtr(-t[:-1])-ndtr(-t[1:]),ndtr(t[1:])-ndtr(t[:-1]))
 assert np.max(abs(np.diff(ndtr(t),axis=0)-u))<2e-15
 return u
assert gaussian(np.array([27.,30.]),np.array([0.]))[0,0]>1e-20
def kernels(lat,lon):
 ids=cKDTree(g.xyz(g.lo,g.la)).query(g.xyz(lon,lat))[1]
 ps=g.dist[ids]
 pd=np.sign(g.sat(lon,lat)-g.sat(g.lo[ids],g.la[ids]))*g.geo.inv(lon,lat,g.lo[ids],g.la[ids])[2]/1852
 S=gaussian(g.s,ps)*weights
 D=gaussian(g.d,pd)
 row=np.array([np.einsum('ik,jk,ij->k',S[5*i:5*i+5],D[5*j:5*j+5],(g.L*(1-g.pod))[5*i:5*i+5,5*j:5*j+5]) for i,j in ref]).T
 assert np.max(np.abs(g.blocks((S@D.T)*g.L*(1-g.pod))[tuple(ref.T)]-row.sum(0)))<1e-14
 return S,D,row
S,D,row=kernels(lat,lon)
assert np.max(abs(S@D.T-g.B))<1e-12
sf=np.load(gridroot/'angles.npy',mmap_mode='r')[-2,K:]
ref0=c.en.VectorizedRK4Engine(c.atm)._simulate_glide(c.t+c.T/3600,c.lat1,c.lon1,c.fl1,c.angle,c.ld)
assert np.max(abs(np.array(ref0[:2]).T-sf))<1e-5
SS,DD,straight=kernels(np.r_[lat[:K],sf[:,0]],np.r_[lon[:K],sf[:,1]])
keep_straight=(sf[:,0]>=-36.5)&(sf[:,0]<=-28)
summaries=[];parts=[];details=[];families=[]
def ratio(a,b): return a/b if b>0 else np.nan
def report(label,keep,steered=False):
 sn,dn,rn=(SS,DD,straight) if steered else (S,D,row)
 m=np.r_[np.ones(K,dtype=bool),keep]
 hr=m&root;dr=m&rec
 counts=rn[dr].sum(0);rs=rn[hr].sum(0);allrows=rn[m].sum(0)
 assert np.all(rn>=0)
 for j,(i,k) in enumerate(ref):
  parts.append(dict(case=label,block=j+1,i=i,j=k,baseline_glide_retained=ratio(allrows[j],row[:,j].sum()),baseline_recovery_retained=ratio(counts[j],row[rec,j].sum()),baseline_root_retained=ratio(rs[j],row[root,j].sum()),root_share_glide=ratio(rs[j],allrows[j]),root_share_recovery=ratio(rs[j],counts[j]),recovery_share_glide=ratio(counts[j],allrows[j])))
 for parent in np.unique(family[rec]):
  fm=family==parent
  q=fm & m
  families.append(dict(case=label,family=parent-100000,n=fm.sum(),retained=q.sum(),retained_weight=ratio(weights[q].sum(),weights[fm].sum()),original_leader=ratio(rn[q,0].sum(),row[fm,0].sum()),original_ten=ratio(rn[q].sum(),row[fm].sum()),share_glide_leader=ratio(rn[q,0].sum(),allrows[0]),share_glide_ten=ratio(rn[q].sum(),allrows.sum())))
 for pool in ('full_plus_recovery','recovery_as_glide','recovery_only','root_only'):
  mm=m if pool=='full_plus_recovery' else hr if pool=='root_only' else dr
  if not mm.any(): continue
  fraction=.25 if pool in ('full_plus_recovery','recovery_as_glide') else 1.
  fine=sn[:,mm]@dn[:,mm].T
  pre,post,det,glide=g.score(g.A,fine,c=fraction)
  if fraction==1: assert abs(post-g.normal(fine*g.L*(1-g.pod))).max()<1e-13
  blocks=g.blocks(post)
  target=blocks[tuple(ref.T)]
  ranks=1+np.sum(blocks.ravel()[:,None]>target,axis=0)
  i,j=top(blocks)[0]
  peaklat,peaklon=center(i,j)
  metrics=dict(case=label,pool=pool,kept_rec=dr.sum(),kept_root=hr.sum(),weight_fraction_rec=weights[dr].sum()/weights[rec].sum(),weight_fraction_root=weights[hr].sum()/weights[root].sum(),raw_top1_rec=ratio(counts[0],row[rec,0].sum()),raw_top1_root=ratio(rs[0],row[root,0].sum()),raw_top10_rec=ratio(counts.sum(),row[rec].sum()),raw_top10_root=ratio(rs.sum(),row[root].sum()),glide=glide,old_rank=ranks[0],old_mass=target[0],ten_mass=target.sum(),overlap=(ranks<=10).sum(),new_i=i,new_j=j,km=wgs.inv(cx,cy,peaklon,peaklat)[2]/1000)
  summaries.append(metrics)
  for k,(si,di) in enumerate(ref):
   details.append(dict(case=label,pool=pool,block=k+1,i=si,j=di,rank=ranks[k],mass=target[k]))
  if pool=='full_plus_recovery':
   print(label,'remain rec root',dr.sum(),hr.sum(),'top1 recovery/root retention',round(metrics['raw_top1_rec'],7),round(metrics['raw_top1_root'],7),'rank mass ten overlap',ranks[0],round(target[0],7),round(target.sum(),7),(ranks<=10).sum(),flush=True)
   if label=='baseline':
    assert abs(target.sum()-.14434055922967431)<1e-12 and ranks[0]==1
    assert abs(rs[0]/allrows[0]-.8794)<.0001
   if label=='remove_root':assert ranks[0]==118
def controls():
 rng=np.random.default_rng(314622)
 # One-cell injections across arbitrary endpoints. Compare direct index and row-kernel aggregation.
 m,n=rng.integers(0,430,4096),rng.integers(0,110,4096)
 planted=np.bincount((m//5)*22+n//5,minlength=86*22)
 assert np.array_equal(planted,g.blocks(np.bincount(m*110+n,minlength=430*110).reshape(430,110)).ravel())
 assert np.all((m//5)*22+n//5 != (m//5)*22+((n+5)%110)//5)
 # 4,096 random endpoint/block kernel checks against direct 5 by 5 summation
 err=[]
 for i,q in zip(rng.integers(0,N+K,4096),rng.integers(0,10,4096)):
  u,v=ref[q]*5
  tile=np.outer(S[u:u+5,i],D[v:v+5,i])*g.L[u:u+5,v:v+5]*(1-g.pod[u:u+5,v:v+5])
  err.append(abs(row[i,q]-tile.sum()))
 assert max(err)<1e-15
 # Diagnostic only. Count-matched scrambled pass labels have no exchangeability interpretation.
 mask=coord[:,6]<=1
 z=[]
 for _ in range(4096):
  k=rng.permutation(mask)
  z.append([np.sum(k&root[rec]),row[rec,0][k].sum()/row[rec,0].sum()])
 z=np.array(z)
 print('4096 injection and scramble trials. Direct kernel worst error',max(err),'random root kept',c.stats(z[:,0]),'leader rec weight retained',c.stats(z[:,1]))
 assert z[:,0].min()>0 and z[:,1].min()>0
 print('root RMS minimum',c.stats(coord[root[rec],4]),'gap m',c.stats(coord[root[rec],6]))
controls()
print('root angles percentiles' ,c.stats(c.delta[root[rec]]))
report('baseline',np.ones(N,dtype=bool))
report('remove_root',~root[rec])
report('no_recovery',np.zeros(N,dtype=bool))
report('rms_only',coord[:,4]<=9.8101)
report('normal',coord[:,6]<=1)
report('fine',coord[:,7]<=1)
for key,kwargs in [('normal_replay',{}),('initial_dive',dict(mode='dive')),('release_turn',dict(mode='noturn')),('actual_midpoint',dict(mode='midpoint')),('full_pressure',dict(full=True)),('relax_speed',dict(S=340)),('relax_accel',dict(A=14.715)),('relax_both',dict(S=340,A=14.715)),('loose',dict(S=340,A=19.62)),('extreme',dict(S=340,A=24.525))]:
 gap=c.run(**kwargs)
 if key=='normal_replay':
  assert np.max(abs(gap-coord[:,6]))<1e-8
  continue
 report(key,gap<=1)
 if key=='release_turn':
  report('straight_glide',keep_straight,True)
  report('straight_glide_screened',keep_straight&(gap<=1),True)
save('summary',summaries)
save('shares',parts)
save('blocks',details)
save('roots',families)
out=[]
for fm in np.unique(family):
 mm=family==fm
 op='recovery' if fm>=100000 else 'full'
 m=mm&np.r_[np.ones(K,dtype=bool),coord[:,6]<=1]
 shares=row[mm].sum(0)/row.sum(0)
 out.append(dict(model=op,family=fm%100000,n=mm.sum(),kept_normal=m.sum(),**{f'block_{j+1}':shares[j]for j in range(10)}))
save('original_families',out)
