from field import *
def endpoint(M,i,variant,layers=8):
 a,b,p=[M[k]for k in ('arc7_lat','arc7_lon','p')]
 t=start;fl=p[:,4+i]
 first=np.deg2rad(p[:,2]);course=first+np.deg2rad(p[:,-1]);ld=p[:,-2]
 def query(t,fl,a,b,leg=False):
  if variant=='source' or (leg and variant=='glide') or (not leg and variant=='step'):
   return atm.query(t,fl,a,b)
  if variant=='clip':return data['R2'].get(t,fl,a,b,floor=400-1e-6)[:3]
  u,v,T=data['R1' if variant=='R1' else 'R2'].query(t,fl,a,b)
  if variant=='temp':u,v,_=atm.query(t,fl,a,b)
  if variant=='wind':T=atm.query(t,fl,a,b)[2]
  return u,v,T
 if i:
  u,v,T=query(t,fl,a,b,True)
  e,n=ground(.8*sound(T),first,u,v)
  a,b=move(a,b,e,n,45)
  t+=45/3600
 H=fl*30.48/layers
 for j in range(layers):
  mid=fl*(1-(j+.5)/layers)
  u,v,T=query(t,mid,a,b)
  V=tas(mid,T)
  dt=H*ld/V
  if variant=='heading':e,n=V*np.sin(course)+u,V*np.cos(course)+v
  else:e,n=ground(V,course,u,v)
  a,b=move(a,b,e,n,dt)
  t+=float(dt.mean())/3600
 return np.array([a,b])
def fine(a,b,w):
 ids=G.cKDTree(G.xyz(G.lo,G.la)).query(G.xyz(b,a))[1]
 px=G.dist[ids];py=np.sign(G.sat(b,a)-G.sat(G.lo[ids],G.la[ids]))*G.geo.inv(b,a,G.lo[ids],G.la[ids])[2]/1852
 F=np.zeros_like(G.B)
 for l in range(0,len(a),4096):
  r=slice(l,l+4096)
  F+=(np.diff(G.ndtr((G.s[:,None]-px[r])/3),axis=0)*w[r])@np.diff(G.ndtr((G.d[:,None]-py[r])/3),axis=0).T
 return F
def assess():
 checks()
 rng=np.random.default_rng(3923)
 X=rng.uniform([24,150,-47.5,82.5],[30,1000,-20,110],(8192,4))
 fn=RegularGridInterpolator(data['R2'].axes,data['R2'].data)
 # Inject affine weather, independently compute exact answers
 axes=data['R2'].axes;coef=rng.normal(size=(4,3));vals=np.stack(np.meshgrid(*axes,indexing='ij'),axis=-1)@coef
 pred=RegularGridInterpolator(axes,vals)(X)
 assert np.max(abs(pred-X@coef))<1e-9 and np.min(np.linalg.norm(pred-np.roll(X,1,axis=0)@coef,axis=1))>.001
 for i,key in enumerate(['u','v','T']):
  t,p,y,x=axes
  z=getattr(atm,key)[-2:,:,np.searchsorted(atm.lat,y)][:,:,:,np.searchsorted(atm.lon,x)]
  np.testing.assert_array_equal(z,data['R2'].data[:,:5,:,:,i])
 out=[]
 for seed in range(5):
  M=[dict(np.load(other/f'seeds/s{seed}_{i}.npz'))for i in range(2)]
  ref=[np.stack([m['end_lat'],m['end_lon']])for m in M]
  chi=np.concatenate([m['chi2_red']for m in M]);w=G.normal(np.exp(np.clip(-6*(chi-chi.min()),-30,0)))
  for tag,layers in [('source',8),('clip',8),('step',8),('temp',8),('wind',8),('glide',8),('R2',8),('R2',32),('R1',32),('heading',32)]:
   z=[endpoint(m,i,tag,layers)for i,m in enumerate(M)]
   for i,((a,b),(a0,b0))in enumerate(zip(z,ref)):
    dist=R.wgs.inv(b0,a0,b,a)[2]/1000
    if tag=='source':assert dist.max()<.01
    if tag=='clip':np.testing.assert_allclose(z[i],baseline[i],atol=1e-10,rtol=0)
    out.append([seed,tag,layers,i,len(a),*np.percentile(dist,[0,5,50,95,100]),np.mean(dist>18.52)])
   F=fine(*np.concatenate(z,axis=1),w)
   assert F.sum()>.99
   if tag=='source':baseline=z
   if seed==0 and tag=='source':assert abs(fine(*np.concatenate(ref,axis=1),w)-G.B).max()<1e-10
   R.record(f'{seed}_{tag}{layers}',b=F)
   if seed==0 and tag in ['R2','R1','heading']:
    np.savez(f'{tag}{layers}.npz',full=z[0],recover=z[1])
 R.save('diff','seed tag layers branch n min p05 median p95 max over10nm',out)
 R.save('map','case detection glide lat lon delta_km peak original_rank original_mass original_ten best_ten overlap no_bathy total_variation',R.results)
if __name__=='__main__':assess()
