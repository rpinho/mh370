import numpy as np,csv,zipfile
from scipy.optimize import brentq, minimize_scalar
from itertools import product
cap=1.5*9.80665
def estimate(q):
 x,y,z=q
 return z,(x-4*y+3*z)/2,x-2*y+z
def end(q,j0):
 h,v,a=estimate(q)
 return h,v+j0/3,min(cap,a+j0)
def motion(s,j,lag):
 h,v,a=s
 assert a>0 and a<=cap and v<0
 if j==float('inf'):
  u=0
 elif j==0:return -v/a,h-v*v/(2*a)
 else:u=(cap-a)/j
 if lag>=-v/a:return -v/a,h-v*v/(2*a)
 h=h+v*lag+.5*a*lag**2;v+=a*lag
 if u>0:
  t=min(u,-2*v/(a+np.sqrt(a*a-2*j*v)))
  h+=v*t+a*t*t/2+j*t**3/6
  v+=a*t+j*t*t/2
 else:t=0
 return lag+t-v/cap,h-v*v/(2*cap)
def threshold(s,lag,floor):
 f=lambda j:motion(s,j,lag)[1]-floor
 if f(0)>=0:return 0.
 if f(float('inf'))<=0:return np.inf
 j=1
 while f(j)<0:j*=2
 return brentq(f,0,j)
def controls():
 rng=np.random.default_rng(792294);err=0;es=0
 ts=np.array([-2.,-1.,0.])
 for k in range(4096):
  h,v,a,j,lag,k1=rng.uniform([100,-70,4,-3,0,.01],[200,-35,14,3,1.8,20])
  q=h+v*ts+a*ts**2/2+j*ts**3/6
  top=end(q,abs(j))
  assert top[1]>=v-1e-10 and top[2]>=a-1e-10
  assert estimate(q[::-1])[1]>0
  if j>0:assert np.max(abs(np.array(top)-[h,v,a]))<1e-10
  else:
   assert end(q,0)[1]>v
   assert end(q,0)[2]>a
  # Cubic interpolation derivatives over the last 2 seconds.
  assert abs(estimate(q)[2]+j-a)<1e-10
  s=(h,v,a)
  t,Z=motion(s,k1,lag)
  def alt(x):
   u=max(0,x-lag);w=max(0,u-(cap-a)/k1)
   return h+v*x+a*x*x/2+k1*(u**3-w**3)/6
  z=minimize_scalar(alt,bounds=(0,19),method='bounded',options={'xatol':1e-9})
  err=max(err,abs(Z-z.fun))
  dt=t/1024
  mid=(np.arange(1024)+.5)*dt
  approx=h+v*t+np.sum((t-mid)*np.minimum(cap,a+k1*np.maximum(0,mid-lag)))*dt
  es=max(es,abs(approx-Z))
  if a<cap-1 and t>lag+.05:
   j2=threshold(s,lag,Z)
   assert abs(j2-k1)<1e-5
 assert err<1e-8 and es<.002
 print('4096 injections, objective residual, 1024-step quadrature residual',err,es)
 for delta in product([-.1524,.1524],repeat=3):
  z,v,a=estimate(delta)
  assert z<=.1524 and v<=4*.1524+1e-10 and a<=4*.1524+1e-10
 x=np.array([-1.,0.,1.])*0.1524
 assert np.isclose(estimate(np.array([x[2],x[0],x[2]]))[1],.6096)
 print('rounding checks 8, paired monotonicity and time reversal checks passed')
def profiles():
 rng=np.random.default_rng(1991)
 n=16
 ts=np.arange(-2,0,1/n)
 J=rng.uniform(.1,6,(4096,1))
 jerks=rng.uniform(-1,1,(4096,2*n))*J
 # Independently integrate piecewise constant jerk forward from -2.
 a=rng.uniform(6,9,len(J))
 v=rng.uniform(-96,-74,len(J))
 h=rng.uniform(270,310,len(J))
 samples=[]
 for i,t in enumerate(ts):
  if i%n==0:samples.append(h.copy())
  j=jerks[:,i]
  h+=v/n+a/(2*n*n)+j/(6*n**3)
  v+=a/n+j/(2*n*n)
  a+=j/n
 samples.append(h.copy())
 H,V,A=estimate(np.array(samples))
 assert np.all(abs(V-v)<=J.ravel()/3+1e-10)
 assert np.all(abs(A-a)<=J.ravel()+1e-10)
 # Invalid nearest rounding model if signs are reversed or time order scrambled.
 signs=np.array([1,-1,1])
 hi=estimate(np.array(samples)+signs[:,None]*.1524)
 bad=estimate(np.array(samples)-signs[:,None]*.1524)
 assert np.all(bad[1]<V) and np.all(hi[1]>V)
 assert np.all(estimate(np.array(samples)[[1,2,0]])[1]>0)
 print('4096 nonconstant-jerk samples with wrong-sign and time-scramble controls')
profiles()
controls()
with zipfile.ZipFile('../../markradio15/src/boeing.zip')as z:
 x=np.loadtxt(z.open('Case 04.csv'),delimiter=',',skiprows=1)
assert np.array_equal(x[:,0],np.arange(454))
q=x[-3:,3]*.3048
print('terminal',q,estimate(q))
diff=np.diff(x[:,3],3)*.3048
print('last 10 s third differences',diff[-8:])
print('last 10 s minimum jerk from 3rd differences (exact, rounded)',max(abs(diff[-8:])),max(0,max(abs(diff[-8:]))-8*.1524))
with open('sensitivity.csv','w') as f:
 w=csv.writer(f);w.writerow(['floor','rounding_ft','lag','Jpre','H','vertical_v','a','Jpost_min','min_h_at_Jpost_same','infinite_jerk_h'])
 for floor,rounding,lag,prior in product([0,10],[0,.5],[0,1],[0,.5,1,2,3,4,8]):
  s=end(q+np.array([1,-1,1])*.3048*rounding,prior)
  j=threshold(s,lag,floor)
  w.writerow([floor,rounding,lag,prior,*np.round([*s,j,motion(s,prior,lag)[1],motion(s,np.inf,lag)[1]],6)])
  if np.isfinite(j) and j>0:assert abs(motion(s,j,lag)[1]-floor)<1e-7
  if np.isfinite(j):assert motion(s,j+.01,lag)[1]>=floor-1e-7
  if j>.01:assert motion(s,j-.01 if np.isfinite(j) else 1e6,lag)[1]<floor+1e-7
for floor,r,lag in product([0,10],[0,.5],[0,1]):
 q1=q+np.array([1,-1,1])*.3048*r
 f=lambda j:motion(end(q1,j),j,lag)[1]-floor
 v=brentq(f,0,8)
 print('equal-cap floor, rounding, lag, min J',floor,r,lag,round(v,6))
