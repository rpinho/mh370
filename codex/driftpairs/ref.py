from controls import *
def test():
 check()
 rng=np.random.default_rng(7715)
 t=np.array([-1.,0.,1.,3.]);x=y=np.arange(-20.,21.)
 shape=(len(t),len(y),len(x),2)
 uv=rng.normal(size=shape).astype('f')*.1
 wind=rng.normal(size=shape).astype('f')*4
 n=4096
 starts=rng.uniform(-14,14,(n,2))
 for a,b in [(uv,wind),(uv,wind*0),(uv*0,wind*0+[4,0])]:
  f,g=[RegularGridInterpolator((t,y,x),z)for z in [a,b]]
  for angle,turn,low in [(20,20,0),(0,20,0),(-20,-20,0),(20,20,2)]:
   def v(day,xy):
    idx=np.column_stack([np.full(n,day),xy[:,::-1]])
    u=f(idx);w=g(idx);W=w[:,0]+1j*w[:,1]
    r=.012*W*np.exp(1j*np.radians(angle))
    r+=.1*np.exp(1j*(np.angle(W)+np.radians(turn)))*((abs(W)>0)&(abs(W)>=low))
    q=u+np.column_stack([r.real,r.imag]);q[:,0]/=np.cos(np.deg2rad(xy[:,1]))
    return q/111195.0802335329
   p=starts.copy()
   for day in np.arange(0,3,.25):
    p+=21600*v(day+.125,p+10800*v(day,p))
   z=integrate([Grid(x,y,t,h)for h in [a,b]],starts,3,frac=.012,theta=angle,extra=.1,turn=turn,low=low)
   err=np.max(abs(z[:,:2]-p))
   assert err<2e-9,err
   if not a.any():
    delta=z[:,:2]-starts
    assert np.all(delta[:,0]>0) and np.all(delta[:,1]*turn>0)
    assert sum(np.abs(delta[:,1]-np.roll(delta[:,1],1))<1e-7)==n
   else:
    shifted=z[rng.permutation(n),:2]-starts[rng.permutation(n)]
    assert sum(np.linalg.norm(shifted-(p-starts),axis=1)<.01)<15
 print('complex reference, rotating total vs additional term, calm, directional controls passed 12 x 4096')
if __name__=='__main__':test()
