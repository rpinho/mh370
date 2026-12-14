from rays import *
from scipy.ndimage import map_coordinates
def verify():
 rng=np.random.default_rng(905846)
 n=8192
 # Each crosses a centered ridge at a random proportion between 0.1 and 0.9.
 L=rng.uniform(.8,1.8,n);f0=rng.uniform(.1,.9,n);f1=1-f0
 i=np.arange(n);idx=i*6+2
 o=np.c_[idx+L*f1,np.full(n,1.5)];p=np.c_[idx-L*f0,np.full(n,1.5)]
 z=np.zeros((6*n,4));z[:]=rng.uniform(-4270,-4150,(n,1)).repeat(6,0)
 pitch=rng.uniform(-10,10,n);z+=pitch.repeat(6)[:,None]*np.tile(np.arange(6),n)[:,None]
 # Test a plane for no false shadows, including on a diagonal.
 for method in ['bi','diag','anti']:assert max(critical(o,p,method,z)[0])<1.e-7
 height=rng.uniform(2,100,n)
 # Piecewise linear tent with exact middle value H and 0 at each endpoint.
 alpha=np.arange(6)[None,:]-2.
 hump=height[:,None]*(1-np.maximum(-alpha/(L*f0)[:,None],alpha/(L*f1)[:,None]))
 z+=hump.reshape(-1,1)
 true=height/f0
 for method in ['bi','diag','anti']:
  val,diff=critical(o,p,method,z)
  assert max(abs(val-true))<1.e-5
  assert (val>true*.999999).all() and (val<true*1.000001).all()
 perm=rng.permutation(n)
 assert np.array_equal(abs(val-true[perm])<1e-5,perm==i)
 print('Ridge visibility 3 profiles x',n,'planes and injections, shuffled mismatches',sum(perm!=i))
 # Bijective grid registration and independent library quadrature
 points=np.column_stack([rng.uniform(0,nr-1,n),rng.uniform(0,nc-1,n)])
 lon,lat=ll(*points.T);x,y=pyproj.Transformer.from_crs(4326,3857,always_xy=True).transform(lon,lat)
 real=np.column_stack([(-1065000-y)/150-.5-r0,(x-8835300)/150-.5-c0])
 assert abs(points-real).max()<1.e-9
 auto=map_coordinates(Z,points.T,order=1)
 assert np.allclose(sample(real),auto,equal_nan=True,rtol=0,atol=1.e-7)
 roll=np.roll(auto,1);good=np.isfinite(roll+auto)
 assert (abs(roll[good]-auto[good])<1.e-6).mean()<.01
 print('Projection and samples',n,'finite samples',np.sum(np.isfinite(auto)),'shifted exact matches',sum(abs(roll[good]-auto[good])<1.e-6))
 # Validate ray formulas against high-resolution independent interpolation at projected coordinates.
 group=[make(s,v)for s in range(10)for v in (0,1)]
 O,P=[np.concatenate([g[i]for g in group])for i in [1,2]]
 idx=rng.choice(len(O),4096,replace=False)
 o,p=O[idx],P[idx]
 for method in ['bi','diag','anti']:
  def independent(a):
   if method=='bi':return map_coordinates(Z,np.moveaxis(a,-1,0),order=1)
   i,j=a.astype(int).T;w,h=(a-a.astype(int)).T
   r,s,t,u=Z[i,j],Z[i,j+1],Z[i+1,j],Z[i+1,j+1]
   if method=='diag':
    return np.where(w>=h,r*(1-w)+t*(w-h)+u*h,r*(1-h)+s*(h-w)+u*w)
   return np.where(w+h<1,r*(1-w-h)+t*w+s*h,u*(w+h-1)+t*(1-h)+s*(1-w))
  actual,_=critical(o,p,method)
  dense=np.zeros(len(o));lin1=independent(o);lin0=independent(p)
  # Include an almost-zero step plus 1,024 equal steps.
  for t in np.r_[1.e-5,np.arange(1,1025)/1024]:
   zt=independent(p+t*(o-p))
   dense=np.maximum(dense,(zt-lin0)/t+lin0-lin1)
  print(method,'analytic-dense max and min',max(actual-dense),min(actual-dense))
  assert max(dense-actual)<1.e-5 and max(actual-dense)<.025
if __name__=='__main__':verify()
