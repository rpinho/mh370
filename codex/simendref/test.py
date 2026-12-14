from core import *
R=6.3e6
Z=14000
def variables(ep):
 s=np.stack([state(-30.584+t*delay,ep)[0]for t in range(2)])
 d=35000000.
 assert min(np.min(norm(s)),norm(ideal))-6.4e6>d
 delta=np.max(norm(s-ideal))+14000
 return d,delta/d
def bounds(ep,D,t):
 B,A,co=terms(*target,0,t,ep)
 d,eps=variables(ep)
 # geodetic up rotates no faster than 1 / minimum principal radius.
 change=D/R+(D+Z)/d
 U=co[-1]/uplink
 lo,hi=U-change,U+change
 return A-84*uplink*(D+Z)/d,A+84*uplink*(D+Z)/d,lo*uplink,hi*uplink,uplink*eps
def gate(v0,v1,ep,D,m,noise=True):
 b0,b1,lo,hi,h=bounds(ep,D,0)
 c0,c1,ll,hh,k=bounds(ep,D,1)
 d,eps=variables(ep)
 # conservative 3D separation and local basis changes over the 8 s pair
 dr=4200.;ds=710.
 frame=2.6*dr/R
 dh=uplink*((dr+ds)/d+dr/d+eps*frame);dz=uplink*((dr+ds)/d+dr/R)
 bias=(uplink+dn)*.4+uplink*84*(dr+ds)/d+dn*84*ds/d
 assert norm(state(-30.584,ep)[1]-state(-30.584+delay,ep)[1])<=.4
 w=int(m[1])if m.startswith('s')and noise else np.inf
 rho=4*np.sqrt(2)/w;z=.3048/w
 def first(A,B,q,j,hor,v):
  e=hor*(norm(v[...,:2])+rho)+j*z
  return (A-e+np.minimum(q*v[...,2],j*v[...,2])).min(1),(B+e+np.maximum(q*v[...,2],j*v[...,2])).max(1)
 l0,r0=first(b0,b1,lo,hi,h,v0);l1,r1=first(c0,c1,ll,hh,k,v1)
 dv=v0-v1
 slack=h*(norm(dv[...,:2])+2*rho)+dh*(norm(v1[...,:2])+rho)+dz*(abs(v1[...,2])+z)+bias+2*hi*z
 upper=(np.maximum(lo*dv[...,2],hi*dv[...,2])+slack).max(1)
 lower=(np.minimum(lo*dv[...,2],hi*dv[...,2])-slack).min(1)
 return (upper>=132)&(lower<=230)&(l1<=26), (upper>=132)&(lower<=230)&(l1<=26)&(r1>=-150)&(l0<=210)&(r0>=28)
def run():
 rng=np.random.default_rng(771134)
 for ep in ['hermite','linear']:
  m=4096
  d=rng.uniform(0,230000,m)
  az=rng.uniform(-180,180,m)
  x,y,_=g.fwd(np.full(m,target[0]),np.full(m,target[1]),az,d)
  second=g.fwd(x,y,rng.uniform(-180,180,m),rng.uniform(0,3300,m))
  h=rng.uniform(-500,13400,m)
  f=[]
  for t,(u,v)in enumerate([(x,y),second[:2]]):
   q,a,co=terms(u,v,h,t,ep)
   l,r,lo,hi,hmax=bounds(ep,235000,t)
   assert np.all((a>=l)&(a<=r)&(co[:,2]>=lo)&(co[:,2]<=hi)&(norm(co[:,:2])<=hmax))
   w=rng.uniform(-150,150,(m,2))
   shift=rng.uniform(17,130,m)if t==0 else shift
   bias=rng.uniform(0,6,m)if t==0 else 0
   noise=rng.uniform(-28,18,m)
   z=([182,-2][t]-a-inner(co[:,:2],w)-shift-bias-noise)/co[:,2]
   f.append(np.column_stack([w,z])[:,None,:])
  pos=gate(*f,ep,235000,'s1')[1]
  wrong=gate(*f[::-1],ep,235000,'s1')[1]
  assert pos.all()and not wrong.any()
  print('paired synthetic frequency',ep,pos.sum(),wrong.sum())
 for k,p in data():
  for m in ['s1','s2','s4','pch','cub']:
   t,v,w,q,r=interval(p,m)
   assert np.all(np.diff(t[:,0])>0)
   assert np.max(norm(q[...,:2]-p[-1,:2]))<205000
   assert np.max(norm(r[...,:2]-p[-1,:2]))<205000
   assert np.max(abs(np.r_[q[...,2].ravel(),r[...,2].ravel()]))<13500
   if not m.startswith('s'):
    assert np.max(norm(q[:,1]-q[:,0]))<100
   for ep in ['hermite','linear']:
    keep=gate(v,w,ep,235000,m)[0]
    if keep.any():
     lim=max(norm(z[keep,:,:2]-p[-1,:2]).max()for z in (q,r))
     assert lim<30000
   if m=='s2':print(k,keep.sum(),lim if keep.any()else '-')
if __name__=='__main__':run()
