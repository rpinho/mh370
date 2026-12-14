from flow import *
from drift import Grid,integrate as other
def test():
 rng=np.random.default_rng(89);n=8192
 g=np.linspace(0,1,9);t=np.arange(6)*.5
 v=rng.normal(size=(6,9,9,2))
 xy=rng.uniform(.01,.99,(n,2));epoch0=.7847
 a,b=field(grid(t,g,g,v),epoch0,xy)
 from scipy.interpolate import RegularGridInterpolator
 q=RegularGridInterpolator((t,g,g),v)(np.c_[np.full(n,epoch0),xy[:,::-1]])
 assert abs(a-q).max()<1.e-10 and not any(b)
 assert sum(np.linalg.norm(q-rng.permutation(q),axis=1)<1.e-5)<10
 # Dry invalidation and wet renormalization
 v[:]=[1.,-2.];v[:,1,1]=np.nan
 sample=np.array([[.13,.13],[.17,.17],[.21,.21],[-1.,0.]])
 ans,stop=field(grid(t,g,g,v),epoch0,sample)
 assert list(stop)==[2,2,0,1] and np.allclose(ans[2],[1.,-2.])
 # Exact spherical constant-vector trajectory injected under all four model labels
 x=np.linspace(-180,180,12);y=np.linspace(-80,80,9);t=np.arange(101)
 def transport(sign):
  return grid(t,x,y,np.full((101,9,12,2),[float(sign),0.]))
 p=rng.uniform([-50,-38],[50,38],size=(n,2));m=np.arange(n)%4
 v=np.array([.02,.032,.01,.03])[m]
 obs=integrate([transport(.02),transport(1),transport(-.01),transport(0)],0,m,p,h=1.)[90]
 want=p.copy();want[:,0]+=v*86400*90/(M*np.cos(np.radians(p[:,1])))
 assert not any(obs[1]) and np.max(abs(want-obs[0]))<1.e-9
 assert sum(np.linalg.norm(want-rng.permutation(obs[0]),axis=1)<.0001)<10
 # Test sign, ties and directional displacement at actual axes
 for axis in axes():
  shift=np.full(n,axis['az']);d=np.full(n,axis['km']*1000)
  lo,la,_=G.fwd(*p.T,shift,d)
  az,_,s=G.inv(*p.T,lo,la)
  assert max(abs(az-shift))<1.e-8 and max(abs(s-d))<.0001
 print('8192 passed coefficient/date interpolation, constant drift injections and controls per axis')
def verify():
 import drift
 ocean,wind=drift.load('ocean.npz');wave,zero=drift.stokes()
 paths=read('paths.csv')
 groups={}
 for z in paths:
  key=(z['day'],float(z['h']),int(z['days']),int(z['model']))
  groups.setdefault(key,[]).append(z)
 n=0;err=0
 for (day,h,d,m),r in groups.items():
  p=np.array([[float(z['x']),float(z['y'])]for z in r])
  a=np.array([[float(z['lon']),float(z['lat'])]for z in r])
  q=other((ocean,wind),p,d,start=(dt.date.fromisoformat(day)-epoch).days,h=h,frac=.012 if m==1 else 0,weight=[0,0,1,-1,1][m],wave=zero if m==4 else wave)
  assert np.array_equal(q[:,3],[int(z['stop'])for z in r])
  e=G.inv(*a.T,*q[:,:2].T)[2];err=max(err,e.max());n+=len(e)
 print('C replica rows, max deviation meters',n,err)
 assert err<.1
if __name__=='__main__':
 import sys
 if len(sys.argv)>1:verify()
 else:test()
