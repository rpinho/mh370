from run import *
from scipy.integrate import solve_ivp
from scipy.optimize import minimize_scalar
rng=np.random.default_rng(37016)
N=4096
x,y=np.repeat(civil,N).reshape(2,N)
bear=rng.uniform(275,305,N)
v=rng.uniform(480,530,N)
tau=rng.choice([1223,1253],N)
X,Y,_=g.fwd(x,y,bear,(v*tau+516*(1281-tau))*K)
b,_,m=g.inv(x,y,X,Y)
rem=(m/K-v*tau-516*(1281-tau))
assert abs(rem).max()<1e-6
assert (abs(np.roll(m,1)/K-v*tau-516*(1281-tau))<1e-6).sum()==0
assert abs((b%360)-bear).max()<1e-8
print('4096 radar reconstructions pass, no mismatched recovered velocity')
# Independent independent motion replay for all turn-limited solutions
rs=list(csv.DictReader(open('cases.csv')))
assert len(rs)==4512
passed=[r for r in rs if r['rate'] and float(r['rate'])<=1.5]
assert all(float(r['ratio'])>1 for r in passed)
assert all(max(abs(float(r[k])) for k in ['freq1','freq2','allcall'])<=7 for r in rows)
def verify(r):
 h0,h1,az,b,d,v0,v1,dv=map(float,[r[k] for k in ('h0','h1','az','mid','turn','v0','v1','dv')])
 def F(t,x):
  u=min(1,t/354);h=(1-u)*h0+u*h1
  speed=K*((1-u)*v0+u*v1+4*u*(1-u)*dv)
  f=max(0,min(t,354-t)/d)
  c=np.interp(t,[0,1e-3],[az,az]) if t<177 else 296
  a1=(b if f>=1 else c+(b-c)*(3*f**2-2*f**3))*rad
  den=1-e2*np.sin(x[1])**2
  return np.array([np.sin(a1)/np.cos(x[1])/(a/den**.5+h),np.cos(a1)/(a*(1-e2)/den**1.5+h)])*speed
 z=np.array([float(r['lon']),float(r['lat'])])*rad
 xyz=np.zeros((2,len(T)))
 for t1,t2 in [(0,d),(d,354-d),(354-d,354),(354,T[-1])]:
  q=solve_ivp(F,(t1,t2),z,method='DOP853',atol=1e-12,rtol=1e-11,dense_output=True)
  mask=(t1<T)&(T<=t2)
  if mask.any():xyz[:,mask]=q.sol(T[mask])/rad
  z=q.y[:,-1]
  if t2==354:miss=g.inv(*(z/rad),*target)[2]
 res=radio(*xyz,h0+(h1-h0)*np.minimum(T/354,1))
 return miss,max(abs(res-[float(r['err'+str(i)]) for i in range(7)]))
checks=np.array([verify(r) for r in passed]);print('independent routes, worst error m and us',len(checks),np.round(checks.max(0),5))
assert checks[:,0].max()<.1 and checks[:,1].max()<.02
# A 0.001 degree sweep, bounding nearest-grid displacement by arc length at full straight range.
a1=np.linspace(275,305,30001)
for k,tau in [('B',1253),('D',1223),('V',1253)]:
 v0=173.5*3600/tau if k!='V'else 516
 dist=(v0*tau+516*(1281-tau))*K/1852
 gap=dist*.0005*rad*1.01
 X,Y,_=g.fwd(*[np.full_like(a1,f) for f in civil],a1,np.full_like(a1,dist*1852))
 d=g.inv(X,Y,*[np.full_like(a1,f) for f in proxy])[2]/1852
 s=g.inv(X,Y,*[np.full_like(a1,f) for f in target])[2]/1852
 for lim in [5,10]:
  ok=d<=lim+gap
  val=s[ok].min()-gap
  length=(v0+max(float(r['vin'])for r in rows))/2*354/3600
  print(k,lim,'min surface NM, max budget, minimal extra peak kt',round(val,3),round(length,3),round(max(0,val-length)*1.5*3600/354,2))
  if k=='B':assert val>length
# Trigger previously fragile short turn integration regression.
p,az,v0=proxy,285,516
for D in [.2,1.,10.]:
 q=np.array(path(p,az,320,D,v0,475,20,8992,12276,.125)[0])
 u=np.array(path(p,az,320,D,v0,475,20,8992,12276,.02)[0])
 assert g.inv(*q,*u)[2]<.05
