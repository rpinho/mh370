"""Second calculation of the constrained wide-domain bound using raw temperature vertices and upper sums."""
from pathlib import Path
import numpy as np,csv,json
def read(name):return list(csv.DictReader(open(name+'.csv')))
D=np.load('data/ncep_20140307_08.npz')
air=D['air'].astype(float)
ts=D['t_sec'].astype(float);levels=D['level_hpa'].astype(float)
assert np.allclose(np.diff(ts),21600) and np.allclose(np.diff(D['lat']),2.5)
assert np.all(np.diff(levels)>0)
R=6371008.8
Z=174400.;G=9.80665
def P(fl):
 return 101325*(1-.0065*fl*30.48/288.15)**(G/(287.05287*.0065))
def by_time(p):
 mask=np.searchsorted(levels,p/100)
 u=np.log(p/100/levels[mask-1])/np.log(levels[mask]/levels[mask-1])
 return air[:,mask-1]+u*(air[:,mask]-air[:,mask-1])
def check():
 # All extrema must be at vertices in time and log-pressure. Minimize *after* time interpolation.
 cols=[by_time(P(310)),by_time(P(350))]
 for i,v in enumerate(levels):
  if P(350)<=v*100<=P(310):cols.append(air[:,i])
 verts=np.array(cols)
 def climate(a,b):
  # Allow additional 60 s travel at 350 m/s and 60 s earlier air sampling.
  la=6.5-(b+60-66132)*350*180/(np.pi*R)
  # Up to 19:30 the forward bound gives latitude above -7 degrees. Thereafter at least 145 m/s south.
  floor=max(la,min(-7.,-36+(87569-b)*145*180/(np.pi*R)))
  sub=verts[:,:,D['lat']>floor-2.5001,:]
  def sample(t):
   i=np.searchsorted(ts,t)
   return np.min(sub[:,i-1]+(t-ts[i-1])/(ts[i]-ts[i-1])*(sub[:,i]-sub[:,i-1]))
  return min(sample(a-61),sample(b),*[sample(t)for t in ts if a-61<t<b])-.02
 # Per-mass strips, replace inverse flow by its largest value in each strip.
 def force(m,fl,mach):
  q=.7*P(fl)*mach*mach*427.8
  s=15.6e-6*1.02*(1+.30*(mach-.84))
  return s*(q*.0148+(G*m)**2/(np.pi*8.68*.85*q))
 t3=(73908+1517*159/331.2)*.45359237
 m0=Z+500-100
 edges=np.linspace(m0,Z+t3-100,35001)
 rates=force(edges,350,.790)
 cap=np.sum(np.diff(edges)/rates[:-1])
 ratio=np.min(force(edges[[0,-1]],350,.84)/rates[[0,-1]])
 assert ratio>1.
 # 120s blocks, credit pre-approach only on intervals terminating strictly before 18:34.
 times=np.unique(np.r_[np.arange(66327.,87569.,120.),87449.416,87569.])
 gain=[]
 for a,b in zip(times,times[1:]):
  gain.append(np.sqrt(climate(a,b)/218.81)*(ratio if b<66840 else 1))
 required=np.r_[0.,np.cumsum(np.diff(times)*gain)]
 lower=(required[-1]-cap)*rates[0]
 early=87449.416-np.interp(cap,required,times)
 print('Independent check, wide box ending at 36 S or north. At least',lower,'kg and',early,'s')
 assert lower>500 and early>210
 # Expected sensitivity to removing the 500 kg deduction
 edges=np.linspace(Z-100,Z+t3-100,35001)
 assert np.sum(np.diff(edges)/force(edges[:-1],350,.790))>np.interp(87449.416,times,required)
def delayed():
 from rank import dataset,lat,compute_flight_likelihood_regimes,norm,raw
 out=[]
 for step in [20,10,5,2.5,1.25]:
  for name in ['hub','boeing','replay','free','low','high']:
   data=dataset(name,step)
   f,d,_=compute_flight_likelihood_regimes(data,lat)
   N=[r for r in data['target_latitude_audit']if r['fl']==350]
   a=np.array(sorted((r['target_lat'],r['est_loiter_min_if_m084'])for r in N))
   delays=np.interp(lat,a[:,0],a[:,1])
   ix=lat>a[-1,0]
   delays[ix]+=np.diff(a[-2:,1])[0]/np.diff(a[-2:,0])[0]*(lat[ix]-a[-1,0])
   northern=np.exp(-.5*(np.maximum(0,delays-35)/5)**2)
   cutoff=np.where(lat>=lat[f.argmax()],1.,f/f.max())
   np.testing.assert_allclose(norm(northern*cutoff),d,atol=1e-15)
   if name=='hub':base=cutoff.copy();ref=d.copy()
   held=norm(northern*base)
   assert abs(held-ref).max()<1.e-15
   out.append(dict(step=step,stock=name,south_start=lat[f.argmax()],max_change_fixed=max(abs(held-ref)),tv_full=abs(d-ref).sum()/2))
 from burn import wr
 wr('delay',out)
if __name__=='__main__':check();delayed()
