from probe import validate
from drift import Grid, integrate
import numpy as np
def coast(z):
 x,y,d,c=z[:,:4].T
 return (c==2)&(x>=110)&(x<=122)&(y>=-36)&(y<=-20)
def check():
 validate()
 n=4096
 rng=np.random.default_rng(332)
 x,y,t=np.arange(85.,126.),np.arange(-46.,-8.),np.array([0.,121.])
 shp=(len(t),len(y),len(x),2)
 zero=np.zeros(shp,'f')
 u=zero.copy()
 u[...,0]=.5
 u[:,:,x>=115,:]=np.nan
 g=Grid(x,y,t,u)
 w=Grid(x,y,t,zero)
 p=rng.uniform([99,-33],[108,-25],(n,2))
 a=integrate([g,w],p,60)
 travel=.5*86400/(111195.0802335329*np.cos(np.radians(p[:,1])))
 days=np.ceil((114.5-p[:,0])/travel*8)/8
 entry=np.ceil((110-p[:,0])/travel*4)/4
 assert coast(a).all()
 assert abs(a[:,0]-(p[:,0]+days*travel)).max()<1e-9
 assert np.array_equal(a[:,2],days)
 assert np.array_equal(a[:,-3],entry)
 assert np.array_equal(a[:,-1],p[:,1]) and np.allclose(a[:,-2],p[:,0]+travel*entry,atol=1e-9,rtol=0)
 assert 0<(days%0.25==0).sum()<n
 b=integrate([g,w],p-[0,12],60)
 assert not coast(b).any() and not np.isfinite(b[:,-3]).any() and (b[:,3]==2).all()
 wrong=(days==rng.permutation(a[:,2])).sum()
 assert wrong<80
 c=integrate([w,w],p,60)
 assert not coast(c).any() and not np.isfinite(c[:,-3]).any()
 print('independent exact dry and gate times, midpoint stops, shifted successes, shuffled timing matches, still successes',n,(days%0.25>0).sum(),coast(b).sum(),wrong,coast(c).sum())
if __name__=='__main__':check()
