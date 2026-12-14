import sys
sys.path.insert(0,'../../markaltref/src')
import model as m
import numpy as np
from pyproj import Geod
def polar(z):
 return np.degrees(np.arctan2(z[...,0],z[...,1])),np.linalg.norm(z,axis=-1)
def fwd(x,y,z,g=m.G):
 return g.fwd(*np.broadcast_arrays(x,y,*polar(z)))[:2]
def derivative(x,y,D,U,h,dt,g=m.G):
 a,b=fwd(x,y,D,g)
 P,E,N,L=m.surface(a,b)
 def diff(sign):
  u,v=fwd(x,y,D+sign*dt*U,g)
  r,_,d=g.inv(a,b,u,v)
  z=np.radians(r)
  geod=d[...,None]*np.stack([np.sin(z),np.cos(z)],-1)
  Q,_,_,T=m.surface(u,v)
  return geod,np.stack([Q-P,Q-P+(T-L)*np.asarray(h)[...,None]],-2)
 (fp,p),(fn,n)=diff(1),diff(-1)
 V=(p-n)/(2*dt)
 k=np.einsum('...ij,...kj->...ik',V,np.stack([E,N,L],-2))
 return (fp-fn)/(2*dt),k
def check(x,y,D,U,h):
 a,k=derivative(x,y,D,U,h,.05)
 b,t=derivative(x,y,D,U,h,.01)
 u,w=derivative(x,y,D,U,h,.1)
 d=max(abs(a-b).max(),abs(k-t).max(),abs(k-w).max(),abs(a-u).max(),abs(k[...,2]).max(),abs(a-k[...,0,:2]).max())
 assert d<1e-4,d
 return a,k[...,1,:2],d
def unit(x):
 return x/np.linalg.norm(x,axis=-1,keepdims=True)
def parallel(x,y,D,U):
 R=6371000.
 g=Geod(a=R,b=R)
 az,r=polar(D)
 _,_,a=g.fwd(*np.broadcast_arrays(x,y,az,r))
 e=unit(D);f=np.stack([e[...,1],-e[...,0]],-1)
 c=np.radians(a+180.)
 q=np.stack([np.sin(c),np.cos(c)],-1)
 t=np.stack([q[...,1],-q[...,0]],-1)
 return ((U*e).sum(-1)[...,None]*q+(U*f).sum(-1)[...,None]*t*np.sinc(r[...,None]/np.pi/R))
rng=np.random.default_rng(572370);n=4096
x=rng.uniform(85,101,n);y=rng.uniform(-40,-30,n)
D=rng.uniform(-9e4,9e4,(n,2));U=rng.uniform(-260,260,(n,2))
a,k,d=check(x,y,D,U,rng.uniform(0,13000,n))
zero,_,_=check(x,y,0*D,U,0.)
assert abs(zero-U).max()<1e-4
g=Geod(a=6371000.,b=6371000.)
sphere=parallel(x,y,D,U)
diff=abs(derivative(x,y,D,U,0.,.05,g)[0]-sphere).max()
assert diff<1e-4
planted,_,_=check(x,y,D,U+[7,0],0.)
res=m.norm(planted-a)
assert abs(res-7).max()<.001
shuff=m.norm(a-a[rng.permutation(n)])
assert sum(shuff>1)>4090
print(n,'synthetic max discrepancies',d,diff,'east injections',res.min(),res.max(),'shuffled rejects',sum(shuff>1))
for j in range(2):
 _,_,error=check(x,y,m.D[j],m.U[j],m.H[j])
 print('translated sample',j,error)
x=np.array([m.LON,m.LON]);y=np.array([m.LAT,m.LAT])
a,k,d=check(x,y,m.D,m.U,m.H)
P=m.predict(m.LON,m.LAT)
print('positions',m.D,'chart velocity',m.U,'numerical error',d)
for name,vel in [('fixed',m.U),('ground',a),('altitude',k),('sphere',parallel(x,y,m.D,m.U))]:
 q=P.copy()
 for j in range(2):
  u,v=fwd(x,y,m.D)
  base,E,N,L=m.surface(u[j],v[j])
  change=(vel[j]-m.U[j])@np.stack([E,N])
  q[:,j+2]+=m.u*((m.direction(m.S[:,j]-base-m.H[j]*L)-m.direction(m.fixed-base))@change)
  orig=m.U.copy()
  try:
   m.U[:]=vel
   assert abs(m.predict(m.LON,m.LAT)[:,j+2]-q[:,j+2]).max()<1e-8
  finally:m.U[:]=orig
 e=m.observed-q[:,2:]
 print(name,'velocity difference m/s',vel-m.U,'Hz change',q[:,2:]-P[:,2:],'error',e,'slacks',m.slack(q),'offset delta interval',e.max()-18,e.min()+28)
 assert min(m.slack(q))>.035 and np.max(abs(q[:,2:]-P[:,2:]))<.016
# Central second derivative halves the step. Curvature remains the same.
def second(t):
 def at(z):
  return m.surface(*fwd(x,y,m.D+z*m.U))[0]
 return (at(t)+at(-t)-2*at(0.))/t**2
assert np.max(abs(second(.2)-second(.1)))<1e-5
