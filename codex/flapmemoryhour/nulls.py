from model import *
from report import scores,subset
def norm(p):return np.linalg.norm(p,axis=-1)
def synthetic():
 n=16384;rng=np.random.default_rng(1939614)
 # Recover projected constant-speed injections in every bearing.
 n0=4096
 P=rng.uniform([54,-23],[59,-18],(n0,2));theta=rng.uniform(-180,180,n0);V=rng.uniform(1,20,n0)*1000
 back=project(P,theta+180,V,6);a,m=vector(back,P)
 for h in [3,6,12,24]:
  check=dist(project(P,a,m,h),project(P,theta,V,h))
  # Same initial heading ignores convergence of meridians over 20 km, upper bound tested explicitly.
  assert max(check)<.12
  assert np.all(check<dist(P,project(P,theta,V,h))*.003)
  print('Injection',h,max(check),'km')
 # Trigger a gap and flag transition at every offset. No changes outside inclusive window should reject.
 for _ in range(4096):
  ix=int(rng.integers(1,50));valid=np.ones(50,bool)
  f=np.arange(50)>=ix;t=np.arange(50)
  expected=(ix<=8 or ix>44)
  assert adjacent(t+f,t*0,valid,1)[20]==expected
  assert adjacent(t,f.astype(int),valid,1)[20]==expected
 # Artificial Brownian displacement, no latent velocity persistence.
 # Simulate position estimates between sparse independently spaced source knots.
 # Alternative centered moving average smoothing of hourly innovations, symmetric and noncausal.
 frames=[-12,-6,0,3,6,12,24]
 def test(p,name,width,fp):
  gap=(p[1]-p[0])/6;recent=(p[2]-p[1])/6
  for h,u in zip(frames[3:],p[3:]):
   delta=u-p[2];still=norm(delta)
   ratio=[norm(delta-v*h).mean()/still.mean() for v in [recent,gap]]
   fp.writerow([name,width,h,n,*np.round(ratio,5)])
   if width==1:assert all(r>1 for r in ratio)
   if name=='linear' and width==6 and h==6:assert ratio[1]>1
   if name=='linear' and width==72 and h==6:assert ratio[1]<.35
 with open('null.csv','w')as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(['smoothing','width_h','horizon','trials','recent_error_over_still','gap_error_over_still'])
  for width in [1,3,6,12,18,24,36,48,72]:
   phase=rng.integers(0,width,n)
   def interp(t):
    v=(t+phase+12)/width;k=v.astype(int)
    return q[j,k]+(q[j,k+1]-q[j,k])*(v-k)[:,None]
   j=np.arange(n)
   q=rng.standard_normal((n,3+36//width,2)).cumsum(axis=1)*np.sqrt(width)
   test([interp(t)for t in frames],'linear',width,w)
   q=rng.standard_normal((n,width+38,2)).cumsum(axis=1).cumsum(axis=1)
   test([(q[:,12+t+width]-q[:,12+t])/width for t in frames],'boxcar',width,w)
def verify_alt():
 # Independent tangent-plane displacement estimate from raw WGS84 positions, ECEF dot projection.
 m=scores();h=read('zalt')
 u=np.flatnonzero((m['coast_km']<50))
 rows=[];scr=[]
 rng=np.random.default_rng(20140919)
 for i in np.unique(m['id'][u]):
  j=u[m['id'][u]==i]
  t,p,*_=h[i];ix=np.searchsorted(t,m['hour'][j])
  assert np.all(t[ix]==m['hour'][j])
  coords=xyz(p)
  lat,lon=np.deg2rad(p[ix]).T[::-1]
  east=np.c_[-np.sin(lon),np.cos(lon),np.zeros(len(lon))]
  north=np.c_[-np.sin(lat)*np.cos(lon),-np.sin(lat)*np.sin(lon),np.cos(lat)]
  def local(d):
   v=coords[ix+d]-coords[ix]
   return np.c_[np.sum(east*v,axis=1),np.sum(north*v,axis=1)]/1000
  for v0,n in [(-local(-6),'recent'),(local(-6)-local(-12),'gap')]:
   for horizon in [3,6,12,24]:
    err=norm(local(horizon)-v0*horizon/6)
    rows.append(np.max(np.abs(err-m[n+'_'+str(horizon)][j])))
  if m['flag'][j[0]]:continue
  # Within-ID independence stress: preserve each trajectory's direction/speed distribution by shuffling origins.
  # No p-values. Repeat shifts 4096 times; current climatology can itself predict downstream travel.
  z=np.arange(len(j));perm=(z[None,:]+rng.integers(1,len(j),(4096,1)))%len(j)
  v0=local(-6)-local(-12)
  base=np.mean(norm(local(6)))
  direct=np.mean(norm(local(6)-v0))
  rotated=np.mean(norm(local(6)[None]-v0[perm]),axis=1)
  scr.append([i,base,direct,rotated.mean()])
 print('Alternate tangent plane max deviation km',max(rows));assert max(rows)<.2
 print('Per ID still/gap/cyclically shifted gap km at 6h',scr)
 print('Equal ID means',np.array(scr)[:,1:].mean(axis=0))
if __name__=='__main__':synthetic();verify_alt()
