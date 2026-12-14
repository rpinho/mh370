from tight import *
from scipy.interpolate import CubicHermiteSpline
def independent(x,y,h,w,t,ep):
 a=np.deg2rad(x);b=np.deg2rad(y)
 E=np.stack([-np.sin(a),np.cos(a),0*a],1)
 N=np.stack([-np.cos(a)*np.sin(b),-np.sin(a)*np.sin(b),np.cos(b)],1)
 K=np.cross(E,N)
 A=6378137.;e2=1-(1-1/298.257223563)**2
 B=A/np.sqrt(1-e2*np.sin(b)**2)
 O=K*B[:,None];O[:,2]*=1-e2
 L=O+K*h[:,None]
 uvw=E*w[:,:1]+N*w[:,1:2]
 date=-30.584+t*delay
 a=np.array([[18177500.,38051700.,440000.],[18178400.,38050800.,390500.]])
 v=np.array([[1.6,-1.51,-81.88],[1.5,-1.58,-83.21]])
 if ep=='hermite':
  spl=CubicHermiteSpline([-600,0],a,v)
  sat=spl(date);sv=spl(date,1)
 else:sat=a[1]+date*v[1];sv=v[1]
 bto=2.e6*(norm(sat-L)+norm(sat-ground))/299792458.-495679
 bfo=112+uplink*(inner(uvw+K*w[:,2:]-sv,unit(sat-L))-inner(uvw,unit(ideal-O)))-dn*inner(sv,unit(sat-ground))
 return bto,bfo
def controls():
 rng=np.random.default_rng(11032)
 for ep in ('hermite','linear'):
  k,m,T,V,Q=cells(ep)
  raw=dict(data())
  # verify cubic control points against original nominal functions and unperturbed velocities
  for group in np.unique(k):
   for kind in np.unique(m):
    ok=(k==group)&(m==kind)
    if not ok.any():continue
    p=raw[group];f,v,a,b=curve(p,kind)
    t=rng.random((sum(ok),1,1))
    u=V[ok];q=Q[ok]
    rel=q[:,:,0]*(1-t)**3+3*q[:,:,1]*t*(1-t)**2+3*q[:,:,2]*t*t*(1-t)+q[:,:,3]*t**3
    rel[...,:2]+=p[-1,:2]
    vel=u[:,:,0]*(1-t)**2+2*u[:,:,1]*t*(1-t)+u[:,:,2]*t*t
    clk=T[ok,0,None]+t[:,:,0]*(T[ok,2,None]-T[ok,0,None])+[0.,delay]
    assert np.max(abs(rel-f(clk)))<1e-6 and np.max(abs(vel-v(clk)))<1e-6
  print('verified all original interpolation cells',len(k),ep)
  hits=0;swaps=0
  for turn in range(32):
   n=128;ids=rng.integers(0,len(k),n);base=subset([k,m,T,V,Q],ids)
   ka,ma,Ta,Va,Qa=base
   for _ in range(turn%4):
    base=split(base);base=subset(base,rng.integers(0,2,n)*n+np.arange(n))
   ka,ma,Ta,Va,Qa=base
   angle=6 if turn%2==0 else 1
   x,y=92.7,-34.8;tail=2000;shift=[-500,0,500][turn%3]
   L,U,A,E=score((x,y),ep,base,tail,shift,angle,0,synthetic=True)
   j=rng.integers(0,L.shape[1],n)
   s=np.where(j*angle>=360,-1,1)
   t=rng.random((n,1,1))
   q=Qa[:,:,0]*(1-t)**3+3*Qa[:,:,1]*t*(1-t)**2+3*Qa[:,:,2]*t*t*(1-t)+Qa[:,:,3]*t**3
   v=Va[:,:,0]*(1-t)**2+2*Va[:,:,1]*t*(1-t)+Va[:,:,2]*t*t
   az=j*angle+rng.uniform(-angle/2,angle/2,n)
   yaw=rng.uniform(-.5,.5,n)
   xx,yy,_=g.fwd(*np.broadcast_arrays(x,y,rng.uniform(-180,180,n),rng.uniform(0,tail,n)))
   w=np.array([int(z[1])if z.startswith('s')else np.inf for z in ma])
   for i in range(2):
    u=q[:,i].copy();u[:,2]+=shift+rng.uniform(-1,1,n);u[:,:2]*=1+rng.uniform(-.01,.01,(n,1));u[:,:2]+=rng.uniform(-8,8,(n,2))
    X,Y,_=g.fwd(xx,yy,az+np.degrees(np.arctan2(s*u[:,0],u[:,1])),norm(u[:,:2]))
    vel=v[:,i]+rng.uniform(-1,1,(n,3))*[4,4,.3048]/w[:,None]
    z=rotate(vel,az+yaw,s)
    b,f=independent(X,Y,u[:,2],z,i,ep)
    low,top,lowf,topf=[a[np.arange(n),j,i]for a in [L,U,A,E]]
    assert ((b>=low)&(b<=top)&(f>=lowf)&(f<=topf)).all()
    swaps+=sum((f[::-1]<lowf)|(f[::-1]>topf))
   hits+=n
  assert hits==4096 and swaps>7000
  print(ep,'tight bounds',hits,'positive',swaps,'of 8192 shuffled individual frequencies rejected')
if __name__=='__main__':controls()
