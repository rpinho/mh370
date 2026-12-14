import numpy as np,west as w
from scipy.spatial import cKDTree
from pyproj import Geod
from pathlib import Path
from datetime import date,timedelta
g=Geod(ellps='WGS84')
rng=np.random.default_rng(20261213)
q=[]
def show(*args):q.append(' '.join(map(str,args)));print(q[-1],flush=True)
a=w._xy
ends=w._indices
assert np.array_equal(a[ends-1],a[np.r_[0,ends[:-1]]])
assert date(2014,11,14)-timedelta(days=50)==date(2014,9,25)
assert date(2014,11,14)+timedelta(days=50)==date(2015,1,3)
for name,x,y,b,c in [('Perth',115.86,-31.95,1,0),('Albany',117.883,-35.019,1,0),('Kalgoorlie',121.46,-30.74,1,0),('Rottnest',115.52,-32,0,1),('Barrow',115.4,-20.78,0,1),('Dirk_Hartog',113.05,-25.75,0,1),('deep_ocean',110.5,-31.5,0,0)]:
 assert bool(w.on_land(x,y,'mainland'))==b and bool(w.on_land(x,y,'islands'))==c
 show(name,x,y,'mainland,island inside + km',b,c,*['%.3f'%float(w.distance_km(x,y,m))for m in ('mainland','islands')])
for x,y in [(-31,115),(110,np.nan),(np.inf,-32),(124.001,-30),(115,-36.001)]:
 for f in (w.distance_km,w.on_land,w.within):
  try:f(x,y)
  except ValueError:continue
  raise Exception('invalid coord accepted')
x=rng.uniform(110,124,100000);y=rng.uniform(-36,-18,100000)
modes=('mainland','islands','all')
d={m:w.distance_km(x,y,m)for m in modes}
land={m:w.on_land(x,y,m)for m in modes}
assert np.array_equal(land['all'],land['mainland']|land['islands'])
assert np.allclose(d['all'],np.minimum(d['mainland'],d['islands']),atol=.001)
for m in modes:
 for r in (10,50,100):
  assert np.array_equal(w.within(x,y,r,m),d[m]<=r)
show('100000 seeded points mask union and 900000 threshold comparisons pass')
for mode in modes:
 for r in (10,50,100):
  # Find offshore edge from ocean to mainland (or Rottnest) by bracketing
  sea=np.full(2048,110.);coast=np.full(2048,115.52);lat=rng.uniform(-32.01,-31.99,2048)
  if mode=='mainland':coast[:]=115.75
  assert (w.distance_km(sea,lat,mode)>r).all() and (w.distance_km(coast,lat,mode)<r).all()
  for _ in range(22):
   mid=(sea+coast)/2
   mask=w.distance_km(mid,lat,mode)<=r
   coast[mask]=mid[mask];sea[~mask]=mid[~mask]
  v=mid+rng.uniform(-.0001,.0001,len(mid));dd=w.distance_km(v,lat,mode);in_range=dd<=r
  assert 850<sum(in_range)<1200 and np.max(abs(dd-r))<.011
  assert np.array_equal(w.within(v,lat,r,mode),in_range)
  show('near-threshold <=11m',mode,r,'inside',sum(in_range),'of',len(mid))
# Independent per-point ellipsoidal azimuthal equidistant projection
# of every segment in the extended regional window, no tree truncation.
ii=np.flatnonzero((a[:-1,0]<134)&(a[:-1,1]<-10))
ii=ii[~np.isin(ii,ends-1)]
u=a[ii];v=a[ii+1]
az,_,dist=g.inv(*u.T,*v.T)
show('segments',len(ii),'max span metres','%.1f'%max(dist))
def project(xx,yy,z):
 h,_,r=g.inv(np.full(len(z),xx),np.full(len(z),yy),*z.T)
 return r*np.exp(1j*np.deg2rad(h))
def brute(xx,yy):
 a=project(float(xx),float(yy),u)
 b=project(float(xx),float(yy),v)-a
 t=np.clip(-(b.conj()*a).real/np.maximum(abs(b)**2,1e-16),0,1)
 dist=abs(a+b*t)
 return [np.min(dist[ii<ends[0]]),np.min(dist[ii>=ends[0]])]
test=np.r_[:12,np.flatnonzero(d['all']<100)[:16]]
expected=np.array([brute(x[j],y[j]) for j in test])
actual=1000*np.stack([d[m][test]for m in modes[:2]],axis=1)
show('28 dual full projections max absolute residual metres','%.4f'%abs(expected-actual).max())
assert abs(expected-actual).max()<1.
# Independent 50 m densified geodesic references via spherical 3D
# all candidates within 1.2% spherical chord of nearest one (WGS84
# Rmax/Rmin <1.011), followed by ellipsoidal checks offshore and inland.
def unit(x,y):
 a,b=np.deg2rad(x),np.deg2rad(y)
 return np.column_stack((np.cos(a)*np.cos(b),np.sin(a)*np.cos(b),np.sin(b)))
count=np.maximum(1,np.ceil(dist/50).astype(int))
j=np.repeat(np.arange(len(ii)),count)
steps=np.arange(len(j))-np.repeat(np.cumsum(count)-count,count)
tx,ty,_=g.fwd(*u[j].T,az[j],dist[j]*steps/count[j])
for mode,sel in [('mainland',ii[j]<ends[0]),('islands',ii[j]>=ends[0])]:
 tree=cKDTree(unit(tx[sel],ty[sel]))
 n=8192
 refs=[]
 xx,yy=tx[sel],ty[sel]
 for i in range(0,n,128):
  vec=unit(x[i:i+128],y[i:i+128])
  near=tree.query(vec,k=1)[0]
  lists=tree.query_ball_point(vec,near*1.012+1e-12)
  size=np.array(list(map(len,lists)));index=np.concatenate(lists)
  xi,yi=np.repeat(x[i:i+128],size),np.repeat(y[i:i+128],size)
  refs.extend(np.minimum.reduceat(g.inv(xi,yi,xx[index],yy[index])[2],np.r_[0,np.cumsum(size)[:-1]]))
 ref=np.array(refs)
 resid=ref-1000*d[mode][:n]
 show('8192 independent dense',mode,'residual min/max metres','%.5f %.5f'%(min(resid),max(resid)))
 assert min(resid)>-1 and max(resid)<26
 for r in (10,50,100):
  safe=abs(ref-r*1000)>26
  assert np.array_equal((ref[safe]<=r*1000),w.within(x[:n][safe],y[:n][safe],r,mode))
Path('checks.txt').write_text('\n'.join(q)+'\n')
