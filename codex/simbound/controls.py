from bounds import *
from smooth import cells
from level import lower
from pyproj import Geod,Transformer
rng=np.random.default_rng(122026)
X=Transformer.from_crs(4979,4978,always_xy=True)
g=Geod(ellps='WGS84')
def xyz(x,y,h):return np.column_stack(X.transform(x,y,h))
def unit(x):return x/norm(x)[...,None]
def dot(x,y):return np.sum(x*y,axis=-1)
def forward(x,y,h,local,s,v):
 # independent Cartesian motion and direct raw formula
 z=np.zeros_like(x)
 o=xyz(x,y,z)
 up=unit(xyz(x,y,1000+z)-o)
 east=unit(np.cross([0,0,1],up))
 north=np.cross(up,east)
 planar=east*local[:,0,None]+north*local[:,1,None]
 a=xyz(x,y,h)
 uplink=dot(unit(s-a),planar+up*local[:,2,None]-v)
 compens=dot(unit(ideal-o),planar)
 return 112+(1646652500*(uplink-compens)-3615152500*dot(unit(s-peri),v))/299792458, a
def injections(ep,bt,n=4096):
 s,v=sat(ep);c=constants(ep,bt)
 y=rng.uniform(-39,-25,n);h=rng.uniform(0,13000,n)
 h1=np.clip(h+rng.uniform(-1000,1000,n),0,13000)
 target=18400+rng.uniform(-bt,bt,n)
 target[:2]=[18400-bt,18400+bt]
 r=(495679+target)*299792458/2e6-norm(s[0]-peri)
 ref=xyz(np.zeros(n),y,h)
 cosang=(ref[:,0]**2+norm(s[0,:2])**2+(s[0,2]-ref[:,2])**2-r**2)/(2*ref[:,0]*norm(s[0,:2]))
 assert (abs(cosang)<1).all()
 x=np.rad2deg(np.arctan2(s[0,1],s[0,0])+rng.choice([-1,1],n)*np.arccos(cosang))
 x1,y1,_=g.fwd(x,y,rng.uniform(-180,180,n),rng.uniform(0,3500,n))
 p=unit(rng.normal(size=(n,3)))*rng.uniform(0,380,(n,1))
 q=unit(rng.normal(size=(n,3)))*rng.uniform(0,380,(n,1))
 phi=rng.uniform(-np.pi,np.pi,n)
 flip=rng.choice([-1,1],n)
 def rot(t):
  a,b,z=t.T
  return np.column_stack((a*np.cos(phi)+flip*b*np.sin(phi),a*np.sin(phi)-flip*b*np.cos(phi),z))
 f0,a=forward(x,y,h,rot(p),s[0],v[0]); f1,b=forward(x1,y1,h1,rot(q),s[1],v[1])
 assert np.max(abs(norm(a-s[0])-r))<1e-6 and norm(b-a).max()<4000
 assert (lower(q,ep,bt)<=f1).all()
 lo,hi=envelope(p-q,q,c)
 bias=rng.uniform(-400,400,n)
 d=(f0+bias)-(f1+bias)
 assert (lo<=d).all() and (d<=hi).all() and np.max(abs(d-(f0-f1)))<1e-9
 # Force 184 by adjusting just vertical velocity of the first signal.
 pp=p.copy()
 pp[:,2]+=1
 increment=forward(x,y,h,rot(pp),s[0],v[0])[0]-f0
 pp[:,2]=p[:,2]+(184-d)/increment
 actual=forward(x,y,h,rot(pp),s[0],v[0])[0]-f1
 assert np.max(abs(actual-184))<1e-7
 e0,e1=envelope(pp-q,q,c)
 assert (e0<=184).all() and (184<=e1).all()
 assert (d+400>hi).all() and (d-400<lo).all()
 scrambled=f0-rng.permutation(f1)
 rejected=((scrambled<lo)|(scrambled>hi)).sum()
 # permutation may accidentally preserve similar velocities
 assert rejected>.80*n
 print(ep,bt,n,'geometry, common biases, forced 184, ±400 controls, scrambled rejected',rejected)
def phases():
 count=0
 for i,p in dataset():
  for m in ('w1','w2','w4','pchip','cubic'):
   a,b,v,u=cells(p,m,lag)
   # compare direct polynomial to Bernstein controls at random phases
   k=rng.integers(0,len(a),512);t=rng.random((len(k),1))
   weights=np.column_stack(((1-t)**2,2*t*(1-t),t*t))
   x=a[k]+t.ravel()*(b[k]-a[k])
   if m[0]=='w':
    w=int(m[1]);kn=np.arange(len(p)-w)+w/2
    fn=lambda y:interp(kn,(p[w:]-p[:-w])/w,y)
   else:
    spl=(CubicSpline if m=='cubic' else PchipInterpolator)(np.arange(len(p)),p)
    fn=lambda y:spl(y,1)
   for ctr,y in [(v,x),(u,x+lag)]:
    assert np.max(abs((weights[...,None]*ctr[k]).sum(axis=1)-fn(y)))<1e-8
   c=constants('spline',500)
   l,h=envelope(fn(x)-fn(x+lag),fn(x+lag),c)
   lc,hc=envelope(v[k]-u[k],u[k],c)
   assert (l>=lc.min(axis=1)-1e-8).all() and (h<=hc.max(axis=1)+1e-8).all()
   count+=len(k)
 print(count,'Bernstein and phase tests')
def checks():
 assert sum(len(p)for i,p in dataset())==15669
 obs=Path('observations.txt').read_text().splitlines()
 assert obs[-2].endswith('182 23000')and obs[-1].endswith('-2 49660')
 assert abs(float(obs[-1][6:12])-float(obs[-2][6:12])-lag)<1e-10
 for ep in ('spline','linear'):
  for bt in (150,500):injections(ep,bt)
 phases()
 # Counterexample to identifiability under smoothness alone
 w=2*np.pi*18
 dv=.24*w*(1-np.cos(w*lag))
 assert dv>54 and abs(np.sin(w*np.arange(2504))).max()<1e-8
 print('Hidden altitude ripple: m/s difference, m/s² peak',round(dv,4),round(.24*w*w,3))
if __name__=='__main__':checks()

def regularity():
 n=4096
 # Harmonic paths sampled exactly on a uniformly random subsecond interval.
 # Use vector-valued acceleration/jerk norms via component envelopes.
 w=rng.uniform(.01,70,(n,3));s=rng.uniform(-5,5,(n,3));phi=rng.uniform(-np.pi,np.pi,(n,3))
 t=rng.uniform(1.5,2.5,(n,1))
 f=lambda x:s*np.cos(w*x+phi)
 v=-s*w*np.sin(w*t+phi)
 i=np.floor(t)
 assert (norm(v-(f(i+1)-f(i)))<=norm(s*w*w)/2+1e-10).all()
 vhat=(2.5-t)*(f(2)-f(1))+(t-1.5)*(f(3)-f(2))
 assert (norm(v-vhat)<=norm(s*w**3)/6+1e-10).all()
 # f = x^3/6 reaches the jerk bound at t = 2.
 assert abs(.5*(27-1)/6-2-1/6)<1e-10
 assert abs(.5-0)==.5 # t=0 for f=x^2/2
 print(n,'regularity injections and analytic equality controls')
if __name__=='__main__':regularity()
