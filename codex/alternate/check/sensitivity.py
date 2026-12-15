"""Fixed 25 km disk and endpoint response to daily averaging, temporal offsets and 0-3% choices."""
from compare import *
def daily_hycom():
 a=np.load('velocity.npz')
 # Trapezoidal mean of linearly interpolated 3-hour data, daily average at noon, endpoint holds for first twelve hours.
 f=a['uv'].transpose(1,2,3,0)*.001
 t=a['t']
 means=[]
 for d in range(16):
  select=(t>=24*d)&(t<=24*(d+1))
  t0=t[select]
  assert t0[0]==24*d and t0[-1]==24*(d+1)
  means.append(np.trapezoid(f[select],x=t0,axis=0)/24)
 return RGI((np.arange(-12,384,24),a['y'],a['x']),np.array([means[0],*means]),bounds_error=True)
def save(name,data):
 with open(name,'w') as f:
  w=csv.DictWriter(f,fieldnames=data[0]);w.writeheader();w.writerows(data)
def main():
 seed=20260308;rng=np.random.default_rng(seed);n=4096;focus=p[0]
 samples=np.column_stack(m.G.fwd(np.full(n,focus[0]),np.full(n,focus[1]),rng.uniform(-180,180,n),25000*np.sqrt(rng.random(n)))[:2])
 f=np.arange(31)/1000.
 out=[];disk=[];daily=[]
 for name,cur in {**model,'HYCOM_daily':daily_hycom()}.items():
  m.c=cur;m.w=winds['R1']
  tf,tr=m.run(np.repeat(p[[0]],31,axis=0),f,track=True)
  assert np.isfinite(tr).all()
  for h in np.arange(0,364,24):
   k=np.argmin(abs(tf-h));q=tr[k,12];u,v=cur([[tf[k],q[1],q[0]]])[0]
   daily.append(dict(model=name,hour=round(tf[k],5),lon=round(q[0],6),lat=round(q[1],6),u=round(u,6),v=round(v,6)))
  for h in [362,364,366]:
   pts=tr[-1] if h==364 else m.run(np.repeat(p[[0]],31,axis=0),f,t1=h)
   ds=m.dist(pts[:,None,:],m.coords[None,:,:])
   k=ds[:,ix].argmin()
   out.append(dict(model=name,hour=h,FD0078_012_km=round(ds[12,ix],4),min_on_grid_km=round(ds[k,ix],4),min_grid_leeway=f[k],min_any_grade5_km=round(ds[:,m.level==5].min(),4)))
  print(name,out[-2],flush=True)
  if name=='HYCOM_daily':continue
  q=m.run(samples,np.full(n,.012))
  assert np.isfinite(q).all();d=m.dist(q[:,None,:],m.coords[None,:,:])
  near=d[:,m.level==5].min(axis=1)
  info=dict(model=name,n=n,frames=int((inside(q).max(axis=1)>=0).sum()),min_to_19_km=round(d[:,ix].min(),4),target_754m=int((d[:,ix]<=0.754094).sum()),target_5km=int((d[:,ix]<=5).sum()),grade5_754m=int((near<=0.754094).sum()),all_754m=int((d.min(axis=1)<=0.754094).sum()),grade5_5km=int((near<=5).sum()),grade5_10km=int((near<=10).sum()))
  print(info,flush=True);disk.append(info)
 save('sensitivity.csv',out);save('nearby.csv',disk);save('departure.csv',daily)
if __name__=='__main__':main()
