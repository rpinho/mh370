from radio import *
from tests import independent
p=dict(data())[4]
ref=float(read('clock')[3]['reference_s'])
def base(m):
 T,u,v,q,r=interval(p,m)
 sel=(T[:,0]<=ref+60)&(T[:,2]>=ref-60)
 q,r=q[sel],r[sel]
 for x in q,r:x[...,:2]-=p[-1,:2]
 return T[sel],np.stack([u[sel],v[sel]],1),np.stack([q,r],1)
def tiles(m,step=30):
 T,V,Q=base(m)
 a=np.arange(0,720,step)
 return np.stack([x.ravel() for x in np.meshgrid(np.arange(len(T)),a,indexing='ij')]+[np.zeros(len(T)*len(a))]*2,1)
def divide(grid,h,step,ts=3):
 a,b,c,d=grid.T
 dx,dy,da=[v.ravel()for v in np.meshgrid([-h/2,h/2],[-h/2,h/2],np.arange(-ts+1,ts,2)*step/(2*ts))]
 out=(grid[:,None,:]+np.stack([0*dx,da,dx,dy],-1)).reshape(-1,4)
 return out[norm(np.maximum(0,abs(out[:,2:])-h/2))<=1e4+1e-7]
# Reflections encoded outside the angle to avoid wrapping at 0.
def evalbox(pos,ep,arr,m,grid,h,step):
 T,V,Q=arr
 i,j,dx,dy=grid.T
 ix=i.astype(int)
 # use a fixed sign tag, retain it on subdivision
 s=np.where(j>=720, -1.,1.)
 phi=np.deg2rad(step/2)
 w=int(m[1]) if m.startswith('s') else np.inf
 vh=4*np.sqrt(2)/w;vz=.3048/w
 _,d,e=vars(ep)
 acc=0.; A=0.; D=0.
 for k in (0,1):
  q=Q[ix,k];v=V[ix,k]
  center=(q.min(1)+q.max(1))/2
  r=norm(q[...,:2]-center[:,None,:2]).max(1)+.01*norm(q[...,:2]).max(1)+12.
  center[:,:2]-=grid[:,2:4]
  r+=min(1e4,h*np.sqrt(2))+phi*norm(center[:,:2])+120.
  z=abs(q[...,2]-center[:,None,2]).max(1)+1.
  # site shift transported through both geodesics
  r+=120*2.6*40000/R+1
  assert np.max(r+norm(center[:,:2]))<45000 and (abs(center[:,2])+z<Z).all()
  x,y,hh=rotate(center,j,s).T
  X,Y,_=g.fwd(*np.broadcast_arrays(*pos,np.degrees(np.arctan2(x,y)),np.hypot(x,y)))
  _,f,c=terms(X,Y,hh,k,ep)
  dl=(r*(1+Z/R)+z)/d
  kh=uplink*(3*r*e/d+(z+r*Z/R)/d+2.6*r/R*e)
  kz=uplink*(dl+r/R)
  sign=1-2*k
  a=rotate(v,j[:,None],s[:,None])
  speed=norm(v[...,:2])
  # exact dependence of horizontal velocity term on common angular residual
  A=A+sign*inner(c[:,None,:2],a[...,:2])
  D=D+sign*(c[:,0,None]*a[...,1]-c[:,1,None]*a[...,0])
  err=(uplink*85*dl)[:,None]+kh[:,None]*(speed+vh)+kz[:,None]*(abs(v[...,2])+vz)
  err+=norm(c[:,:2])[:,None]*(vh+speed*np.deg2rad(.5))+abs(c[:,2,None])*vz
  acc=acc+sign*(f[:,None]+c[:,2,None]*v[...,2])+err
 top=np.where(abs(np.arctan2(D,A))<=phi,np.hypot(A,D),A*np.cos(phi)+abs(D)*np.sin(phi))
 return (acc+top).max(1)+1e-7
def check():
 rng=np.random.default_rng(326114)
 for ep in ('hermite','linear'):
  for m in ('s1','s2','s4','cub','pch'):
   arr=base(m);T,V,Q=arr;f,v,*_=curve(p,m)
   grid=tiles(m)
   grid[:,1]+=np.where(grid[:,1]>=360,720,0)
   good=bad=swaps=0
   for l in range(4):
    n=2048;idx=rng.integers(0,len(grid),n);a=grid[idx];h=10000.;step=30.
    for j in range(l):
     div=divide(a,h,step)
     a=div[rng.integers(0,len(div),n)];h/=2;step/=3
    pos=(93.,-34.)
    lim=evalbox(pos,ep,arr,m,a,h,step)
    i,j,dx,dy=a.T;ix=i.astype(int)
    draw=lambda *shape:rng.uniform(-1,1,shape)
    t=T[ix,0]+(1+draw(n))/2*(T[ix,2]-T[ix,0]);t[::4]=T[ix[::4],0];t[1::4]=T[ix[1::4],2]
    s=np.where(j>=720,-1,1);angle=j+step/2*draw(n)
    angle[2::4]=j[2::4]+step/2
    u=a[:,2:4]+h*draw(n,2)
    # Euclidean projection onto disk can shift points beyond the selected box, use nearest in-box point instead
    skip=norm(u)>1e4
    u[skip]=np.sign(a[skip,2:4])*np.maximum(0,abs(a[skip,2:4])-h)
    assert np.max(norm(u))<=1e4+1e-7
    X,Y,_=g.fwd(*np.broadcast_arrays(*pos,180*draw(n),120*draw(n)))
    w=int(m[1]) if m.startswith('s')else np.inf
    vals=[]
    for k in (0,1):
     q=f(t+k*delay).copy();q[:,:2]-=p[-1,:2]
     q[:,:2]=q[:,:2]*(1+.01*draw(n,1))-u+8*draw(n,2)
     q[:,2]+=draw(n)
     b=rotate(q,angle,s)
     xp,yp,_=g.fwd(X,Y,np.degrees(np.arctan2(*b[:,:2].T)),norm(b[:,:2]))
     vv=v(t+k*delay)+draw(n,3)*[4,4,.3048]/w
     z=rotate(vv,angle+.5*draw(n),s)
     vals.append(independent(xp,yp,b[:,2],z,k,ep)[1])
    diff=vals[0]-vals[1]
    assert (diff<=lim).all()
    good+=len(diff);bad+=(diff+40>lim).sum();swaps+=(vals[0]-vals[1][::-1]>lim).sum()
   print(ep,m,good,bad,swaps,flush=True)
   assert bad>=8100 and swaps>1000
if __name__=='__main__':check()
