from inputs import *
import itertools,math
from functools import lru_cache
from scipy.optimize import brentq
U=3.665
marks=np.loadtxt('centroids.csv',delimiter=',',skiprows=1)[:,1:]
def allroutes(m):
 # Enumerate undirected traversals. Both orientations have identical length.
 n=len(m);D=dist(m[:,None,:],m[None,:,:]);T=np.full((n,n),np.inf);P={}
 for a,b in itertools.combinations(range(n),2):
  rest=[q for q in range(n)if q not in (a,b)]
  ids=np.array([(a,*x,b)for x in itertools.permutations(rest)])
  total=D[ids[:,1:],ids[:,:-1]].sum(1)
  p=ids[total.argmin()]
  P[a,b]=p;P[b,a]=p[::-1]
  T[a,b]=T[b,a]=total.min()
 return T,P
def relax(d0,d1,width,V=15,acc=None,hold=0,unc=0,clock=0):
 # Upper chord to acceleration ramp v*t^2/(2*tau), extended by speed cap. 
 # For t in [a,b] and each mark separately, d >= max(0,L(t),R(t)).
 # Max over t of ±t-d/U occurs at endpoints or piecewise linear knots/roots.
 tau=0 if acc is None else V*1852/3600/acc/3600
 out=[np.full_like(d0,np.inf)for _ in range(3)]
 zero=np.zeros_like(d0)
 def value(t):
  def R(z):return V*np.maximum(np.maximum(z*.5,z-tau/2),0)
  low=np.maximum(np.maximum(d0-R(t-hold+clock),d1-R(width-t+clock))-unc,0)
  for k,f in enumerate((low/U,low/U+t,low/U-t)):out[k]=np.minimum(out[k],f)
 # Extend event time if fix clock is uncertain
 pts=np.unique(np.clip([-clock,hold-clock,hold+tau-clock,width-tau+clock,width+clock],-clock,width+clock))
 for a,b in zip(pts[:-1],pts[1:]):
  def coeff(z,dz):
   slope=0 if z<=0 else (V/2 if z<tau else V)
   return slope*dz
  mid=(a+b)/2
  left=coeff(mid-hold+clock,+1)
  right=coeff(width-mid+clock,-1)
  def radius(z):return V*max(z/2,z-tau/2,0)
  A=d0-radius(a-hold+clock)-unc
  B=d1-radius(width-a+clock)-unc
  value(a);value(b)
  for rise,rate in [(A-B,left-right),(A,left),(B,right)]:
   if rate:value(np.clip(a+rise/rate,a,b))
 return out
def test():
 rng=np.random.default_rng(2019)
 n=4096
 p=rng.uniform([87,-38],[99,-30],(n,2));az=rng.uniform(-180,180,n)
 target=G.fwd(*p.T,az,rng.uniform(1,50000,n))[:2]
 dt=rng.uniform(1/3,1,n);v=15
 def endpoint(d):
  tau=15*1852/3600/.1/3600
  z=np.where(d<tau,d*d*.5/tau,d-.5*tau)*v*rng.uniform(.7,1,n)
  return np.column_stack(G.fwd(*p.T,rng.uniform(-180,180,n),z*1852)[:2])
 x,y=endpoint(dt-1/3),endpoint(1-dt)
 d=dist(p,np.column_stack(target))/U
 a,b,c=relax(dist(x,np.column_stack(target)),dist(y,np.column_stack(target)),1,15,.1,1/3)
 assert ((a<=d+1e-8)&(b<=d+dt+1e-8)&(c<=d-dt+1e-8)).all()
 assert ((b>d[rng.permutation(n)]+dt).mean()>.35)
 # Tight positive and negative analytical controls, planted stop tangency.
 tau=15*1852/3600/.1/3600
 for ramp in [0,tau]:
  t=rng.uniform(.5,.9,n)
  m=rng.uniform(2,100,n)
  aa=m+v*(t-1/3-ramp/2);bb=m+v*(1-t-ramp/2)
  k,l,u=relax(aa,bb,1,15,.1 if ramp else None,1/3)
  err=max(abs(k-m/U).max(),abs(l-t-m/U).max(),abs(u+t-m/U).max())
  assert err<1e-10
  assert (k>m/U-1e-6).all() and (k<m/U+1e-6).all()
 # Early tangencies can favor an event whose stop overlaps the prior fix.
 x,y,z=relax(6.,14.,1,15,None,1/3)
 assert abs(y-6./U)<1e-10 and y<5/U+.4
 print('4096 injected geographic, shuffled, and exact ramp checks passed')
def sampled(k,t,R,xy,prior,T):
 step=t[1];rate=np.r_[dist(xy[0],prior)/step,dist(xy[:-1],xy[1:])/step]
 def compute(cap,life,allow):
  num=hits=0;best=(-np.inf,)
  for i in range(0 if allow else 1,len(t)-1):
   if rate[i]>cap:continue
   j=np.flatnonzero((t>t[i]+3)&(t<=t[i]+life)&(rate<=cap))
   if not len(j):continue
   num+=len(j)
   dist3=R[i,:,None]+T+R[j,None,:]
   val=(t[j]-t[i]-3-dist3.min(axis=(1,2))/U)/10
   hits+=sum(val>=3)
   m=val.argmax()
   best=max(best,(float(val[m]),i,j[m]))
  return num,hits,*best
 for cap in [3,5,20]:
  for life in [60,65,76]:
   baseline=compute(cap,life,False);extra=compute(cap,life,True)
   print('sample',k,cap,life,*baseline[:2],round(baseline[2],5),*baseline[3:],'extra',extra[0]-baseline[0],extra[1]-baseline[1],round(extra[2]-baseline[2],7))
def upper(t,R,T,V,acc,h,life,meters=0,sec=0):
 dt=t[1];clock=sec/3600
 d,a,b=relax(R[:-1],R[1:],dt,V,acc,h,meters/1852,clock)
 # Allow any duration in cell pair, independently cap on endurance.
 # Do not assume all three extrema simultaneously realizable.
 mx=-1e6;where=None;one=np.full(10,-1e6)
 for lag in range(0,min(len(d),int((life+2*clock)/dt)+2)):
  ii=slice(0,len(d)-lag);jj=slice(lag,len(d));u=lag*dt
  one=np.maximum(one,np.minimum(life-d[ii]-d[jj],u-a[ii]-b[jj]).max(0)-3)
  # For lag<32 h the internal traversal alone precludes a three-hour-per-mark case.
  # Calculate every lag anyway for December.
  cap=life-d[ii,:,None]-d[jj,None,:]
  free=u-a[ii,:,None]-b[jj,None,:]
  score=np.minimum(cap,free)-T/U-3
  if score.max()>mx:
   i,x,y=np.unravel_index(score.argmax(),score.shape)
   mx=score[i,x,y];where=(int(i),int(i+lag),int(x),int(y))
 return mx,where,one
def main():
 test()
 T,orders=allroutes(marks)
 print('minimum tour',T.min())
 entries=[]
 for k in ['J','D','D7']:
  stamp,xy,t,rows,prior,pos=get(k)
  R=dist(xy[:,None,:],marks)
  sampled(k,t,R,xy,[prior[2],prior[1]],T)
  settings=[(v,None,0,f,0,0,1)for v in (15,20)for f in (60,65,76)]
  settings.extend((20,None,0,65,300,60,q)for q in [1,2,4])
  if k=='J':
   settings.extend((15,a,1/3,65,0,0,1)for a in [.03,.06,.1,.2,1,None])
   settings.extend((15,.1,1/3,65,m,c,q)for m,c,q in [(1,0,1),(10,0,1),(300,0,1),(0,1,1),(0,60,1),(0,0,2)])
  for v,a,h,f,m,c,q in settings:
   # thinning, pad with last held location after final epoch if needed, regularized below.
   T0=t[::q];R0=R[::q]
   if T0[-1]<t[-1]:
    T0=np.r_[T0,T0[-1]+q*t[1]]
    R0=np.vstack([R0,R[-1]])
   best,where,one=upper(T0,R0,T,v,a,h,f,m,c)
   entries.append([k,v,a,h,f,m,c,q,*where,round(best/10,7),round(60*(best-30),5),round(one.min(),6),round(one.max(),6),sum(one>=6)])
 with open('upper.csv','w')as f:
  w=csv.writer(f);w.writerow('period ship accel hold life meters seconds thin dep rec first last each_h spare_min worst_single best_single six'.split());w.writerows(entries)
if __name__=='__main__':main()
