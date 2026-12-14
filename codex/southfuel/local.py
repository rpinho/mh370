from run import *

def height(p):
 base=216.65/288.15
 edge=1013.25*base**(f.G/(.0065*f.R))
 return np.where(p<edge,11000-f.R*216.65/f.G*np.log(p/edge),f.pressure_height(p))

def local(model):
 t,h,P,T,V,tan,n2,qS=model
 H=height(P);temp=np.sqrt(T/f.standard(H));kt=V/e.K/temp
 rate,out=f.interp(H/30.48,kt)
 assert np.max(out)==0 and np.all(np.diff(t)>0)
 def solve(k):
  b=t*0
  for i in range(25):
   d=qS/(f.Z*np.exp(f.L*b)*f.G)
   ratio=(.034*d+.051*n2/d+tan)/(.034*d+.051/d)
   assert ratio.min()>.1
   q=f.cumulative_trapezoid(k*ratio*rate*temp/3600,t,initial=0)
   y=q[-1]-q
   if abs(y-b).max()<1e-11:return f.F-f.Z*np.expm1(f.L*y[0])
   b=y
  raise ArithmeticError
 return dict(local97=solve(.97),local=solve(1.),local103=solve(1.03),local94=solve(.94),mach=max(V/np.sqrt(1.4*f.R*T)))

def controls():
 rng=np.random.default_rng(777);z=rng.uniform(9500,12200,4096);T=f.standard(z)
 p=1013.25*(T/288.15)**(f.G/(.0065*f.R))*np.exp(-f.G*np.maximum(z-11000,0)/(f.R*T))
 assert max(abs(height(p)-z))<1e-8 and min(abs(height(p)-np.roll(z,1)))>1e-8
 assert max(abs(f.pressure_height(p)-z))>10
 fl,kt,_,_,h,_=f.table.T
 rate,o=f.interp(fl,kt)
 assert max(abs(rate*h-1))<1e-10 and not o.any()
 a=s.fit(f.table);r=s.endurance(a,fl,kt)
 print('4096 altitude roundtrips, 4096 shuffled rejects, 22 table knots, smooth flow error %',min(100*(h/r-1)),max(100*(h/r-1)))
 return a
if __name__=='__main__':
 a=controls();out=[]
 for r in e.read(root/'lightcall/early.csv')[:8]:
  assert r['i']=='0'
  for step in (10,2):
   m=path(r,step)
   for endpoint in [f.end,w.t1]:
    p=tuple(q[m[0]<=endpoint]for q in m)
    assert abs(p[0][-1]-endpoint)<1e-6
    out.append(dict(case=r['model'],smooth=r['smooth'],step=step,end=endpoint,**local(p),smooth94=f.F-s.trajectory(a,p,factor=.94)))
 e.write('alternative',out)
 for k in list(out[0])[4:]:
  x=np.array([r[k] for r in out]).reshape(-1,2,2);err=abs(x[:,0]-x[:,1]).max();print(k,x[:,1,:].min(0),x[:,1,:].max(0),err);assert err<1
