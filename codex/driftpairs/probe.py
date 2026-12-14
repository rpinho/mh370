from ref import test
from drift import *
from scipy.interpolate import RegularGridInterpolator
def validate():
 test()
 rng=np.random.default_rng(987)
 axes=[np.arange(-1.,6.),np.arange(-20.,21.),np.arange(-21.,22.)]
 a,b,w=[(rng.normal(size=(*map(len,axes),2))*s).astype('f') for s in [.08,6,.1]]
 ref=[RegularGridInterpolator(axes,f)for f in [a,b,w]]
 A,B,W=[Grid(axes[2],axes[1],axes[0],v)for v in [a,b,w]]
 n=4096;starts=rng.uniform(-10,10,(n,2))
 for theta,low,angle in [(20,-2,0),(20,0,20),(0,0,0),(10,0,-20)]:
  def flux(p,t):
   u,v,z=[f(np.column_stack([np.full(n,t),p[:,::-1]])) for f in ref]
   mag=np.hypot(*v.T)
   speed=.1*np.minimum(1,mag/2)if low else np.full(n,.1)
   az=np.arctan2(v[:,1],v[:,0])+np.deg2rad(theta)
   wz=np.arctan2(z[:,1],z[:,0])+np.deg2rad(angle)
   a=u+np.column_stack([np.cos(az),np.sin(az)])*speed[:,None]+np.column_stack([np.cos(wz),np.sin(wz)])*np.hypot(*z.T)[:,None]
   a[:,0]/=np.cos(np.deg2rad(p[:,1]))
   return a/111195.0802335329
  p=starts.copy()
  for t in np.arange(0,4,.25):p+=21600*flux(p+10800*flux(p,t),t+.125)
  r=integrate((A,B),starts,4,wave=W,weight=1,rot=angle,extra=.1,theta=theta,low=low)
  assert abs(p-r[:,:2]).max()<1e-10
  wrong=integrate((A,B),starts,4,wave=W,weight=-1,rot=angle,extra=.1,theta=theta,low=low)
  assert (np.linalg.norm(wrong[:,:2]-p,axis=1)<.001).sum()<5
  print(theta,low,angle,'4 day errors in deg',abs(p-r[:,:2]).max())
if __name__=='__main__':validate()
