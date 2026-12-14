import sys
sys.path[:0]=['../../markkinbound/src','../../markaltref/src']
import model as m
from kernel import Q,check,heights,frequencies,epochs
import numpy as np
import csv,json
from scipy.optimize import linprog
from scipy.sparse import coo_matrix
from pathlib import Path
base=Path('../../markkinbound/src')
assert Path('radio.json').read_bytes()==(base/'radio.json').read_bytes()
def interval(y):
 # y is observed minus uncorrected, one shared correction and a nonnegative first-only change.
 l=(y-18).max(axis=-2)
 r=(y+28).min(axis=-2)
 low=np.maximum(l[...,1],17);high=np.minimum.reduce([r[...,1],r[...,0],np.full_like(low,130.)])
 ok=(low<=high)&(l[...,0]<=r[...,0])
 return ok,high,np.maximum(0,l[...,0]-high)
def control():
 n=4096;rng=np.random.default_rng(6572)
 h0,v0=rng.normal(size=(2,n))
 acc=rng.uniform(-6,6,(n,21));dt=rng.uniform(.01,1,(n,20))
 t=np.cumsum(dt,axis=1);T=t[:,-1,None]
 a,b=acc[:,:-1],acc[:,1:]
 dv=dt*(a+b)/2
 w=np.cumsum(dv,axis=1)-dv+v0[:,None]
 h=h0+np.sum(dt*w+dt**2*(a/3+b/6),axis=1)
 v=v0+np.sum(dv,axis=1)
 # independent exact Gauss rule
 dh=dv=0
 for c in (.5-1/np.sqrt(12),.5+1/np.sqrt(12)):
  z=(a+c*(b-a))*dt/2
  dh=dh+np.sum((T-t+(1-c)*dt)*z,axis=1);dv=dv+np.sum(z,axis=1)
 assert abs(dh+h0+T[:,0]*v0-h).max()<1e-9 and abs(dv+v0-v).max()<1e-9
 y=rng.uniform(17,130,(n,1,1))+rng.uniform(0,6,(n,1,1))*[1,0]+rng.uniform(-28,18,(n,2,2))
 def gate(z):
  t,w,r=interval(z)
  ok=t&(r<=6)
  # independent intersection
  low=(z-18).max(axis=1); high=(z+28).min(axis=1)
  g=np.maximum.reduce([np.full(n,17.),low[:,1],low[:,0]-6])
  q=np.minimum.reduce([np.full(n,130.),high.min(axis=-1)])
  assert np.array_equal(ok,(g<=q)&(low[:,0]<=high[:,0]))
  return ok
 scr=y.copy();scr[:,:,1]=scr[rng.permutation(n),:,1]
 assert gate(y).all() and not gate(y+[180,0]).any()
 print(n,'integration checks and injections. Disjoint accepted 0. Shuffled accepted',sum(gate(scr)))
control()
H=heights()
cert={}
for row in json.loads((base/'duals.json').read_text()):
 if row['cap']!=6 or row['halfwidth'] not in ['0','0.5']:continue
 j,b,k=check(row,H)
 D,_=frequencies(6,row['ep1'],row['ep2'])
 assert Q(row['lower'])<=j<Q(row['lower'])+Q(1,100000)
 cert.setdefault(row['halfwidth'],[]).append((D+6-b,k))
for e in cert:
 v=max((a-6)/k for a,k in cert[e])
 print('old bound',e,float(v))
 assert int(v*100000)=={'0':2385255,'0.5':785866}[e]
def link(h,v):
 oh,ow=m.H.copy(),m.W.copy()
 try:
  m.H[:]=h;m.W[:]=v
  p=m.predict(m.LON,m.LAT)
  return p[:,:2],p[:,2:]-m.warm
 finally:m.H[:]=oh;m.W[:]=ow
def solve(width,J,res):
 # variables one height, vertical speed and acceleration triple per node, then common and extra
 t=np.unique(np.r_[np.arange(298,317,1/res),m.T,317])
 n=len(t);bds=[(None,None),(None,None),(-6,6)]*n+[(17,130),(0,150)]
 eps=float(width)*.3048
 h0=float(H[303])
 for i in epochs:
  q=float(H[i])-h0+70*(i-303)
  bds[3*np.searchsorted(t,i)]=(q-eps,q+eps)
 eq=[];ub=[];rhs=[]
 def le(c,z):
  ub.extend((len(rhs),k,v)for k,v in c);rhs.append(z)
 for i,dt in enumerate(np.diff(t)):
  for j,co in enumerate([[1,dt,dt*dt/3,-1,0,dt*dt/6],[0,1,dt/2,0,-1,dt/2]]):
   eq.extend((2*i+j,3*i+k,v*1024)for k,v in enumerate(co)if v)
  for sign in [-1,1]:le([(3*i+2,sign),(3*i+5,-sign)],dt*J)
 idx=np.searchsorted(t,m.T)
 _,f0=link(m.H,np.zeros(2));_,f1=link(m.H,np.ones(2));coef=f1-f0
 for ep in range(2):
  for j,i in enumerate(idx):
   delta=m.observed[j]-f0[ep,j]+70*coef[ep,j]
   for sign in [-1,1]:
    le([(3*i+1,sign*coef[ep,j]),(3*n,sign),(3*n+1,sign*(1-j))],sign*delta+(28 if sign==1 else 18)-.001)
 def mat(a,r):
  i,k,v=zip(*a);return coo_matrix((v,(i,k)),shape=(r,3*n+2)).tocsr()
 cost=np.zeros(3*n+2);cost[-1]=1
 z=linprog(cost,A_eq=mat(eq,2*n-2),b_eq=np.zeros(2*n-2),A_ub=mat(ub,len(rhs)),b_ub=rhs,bounds=bds,method='highs-ds',options={'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9})
 if not z.success:
  assert z.status==2
  return ['grid infeasible']+['']*7
 h,v,a=z.x[:-2].reshape(-1,3).T;h=h+h0-70*(t-303);v=v-70
 assert max(abs(a))<=6+1e-8 and max(abs(np.diff(a)/np.diff(t)))<J+1e-6
 assert max(abs(h[np.searchsorted(t,list(epochs))]-list(map(float,H.values()))))<=eps+1e-6
 for i in np.r_[np.searchsorted(t,list(epochs)),idx]:
  dt=np.diff(t[:i+1]);hv=h[0]+v[0]*(t[i]-t[0]);vv=v[0]
  for c in (.5-1/np.sqrt(12),.5+1/np.sqrt(12)):
   b=(a[:i]+c*np.diff(a[:i+1]))*dt/2
   hv+=np.sum((t[i]-t[:i]-c*dt)*b);vv+=b.sum()
  assert abs(hv-h[i])<1e-5 and abs(vv-v[i])<1e-6
 B,F=link(h[idx],v[idx]);common,extra=z.x[-2:]
 e=m.observed-F-[common+extra,common]
 score=np.max(m.timing(np.concatenate([B,F],axis=1)))
 assert score<1 and e.min()>-28 and e.max()<18
 ok,_,extra2=interval(m.observed-F)
 assert ok and extra2<=extra+1e-6
 if res==64:np.savetxt(f'curve_{width}_{J}.csv',np.column_stack([t,h,v,a]),fmt='%.12g',delimiter=',',header='t,h,v,a',comments='')
 return ['fit',*np.round([extra,common,e.min(),e.max(),score,*v[idx]],7)]
with open('results.csv','w')as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow('ft peak mesh lower status upper shared err_min err_max timing v1 v2'.split())
 for width in ['0','0.5']:
  for J in [2,3.155,4,6,8,15,24,26]:
   low=max(Q(0),max(a-k*Q(str(J)) for a,k in cert[width]))
   for res in [16,64]:
    out=solve(width,J,res)
    assert out[0]!='fit' or out[1]>=float(low)-1e-7
    w.writerow([width,J,res,int(low*1000000)/1e6,*out]);f.flush()
