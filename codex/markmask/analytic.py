from route import *
def extremum(A,B,C,v,hold,r):
 # min(d/U ± t). d lower envelopes from three clocks. U in kn. r in NM.
 # exact minima over 0 to 1 from an arrangement of lines, including max(.,0)
 lines=[(A,0),(A+v*hold,-v),(B-v,v),(C-r,0),(C-r-v*.5,v),(C-r+v*(.5+hold),-v),(np.zeros_like(A),0)]
 vals=[np.full_like(A,np.inf)for _ in range(3)]
 def at(t):
  d=np.maximum.reduce([A-v*np.maximum(0,t-hold),B-v*(1-t),C-r-v*np.maximum(0,np.maximum(.5-t,t-.5-hold)),np.zeros_like(A)])
  for n,k in enumerate([0,1,-1]):vals[n]=np.minimum(vals[n],d/U+k*t)
 for t in (0,hold,.5,.5+hold,1):at(t)
 for j,(c,m)in enumerate(lines):
  for c1,m1 in lines[:j]:
   if m!=m1:at(np.clip((c-c1)/(m1-m),0,1))
 return vals
def audit(V,h):
 # enumerate all 32–66 hour shifts with arbitrary non-specific legs and minimum distance cost within that pair
 candidates=[]
 for lag in range(32,67):
  # Coarse, different rule. Let d >= closest adjacent fix range minus half-cadence allowance.
  L=np.maximum(np.minimum(dist[1:],dist[:-1])-.5*V,0)
  z=min(65,lag+1)-33-(L[:-lag,:,None]+L[lag:,None,:]+T)/U
  for i,a,b in np.argwhere(z>=-.001):candidates.append((i,i+lag,a,b))
 if not candidates:return -999,[]
 i,j,a,b=np.array(candidates).T
 def check(m):
  e1,f1,_=extremum(dist[i,a],dist[i+1,a],C[i,a],V,h,m/1852)
  e2,_,f2=extremum(dist[j,b],dist[j+1,b],C[j,b],V,h,m/1852)
  spare=np.minimum(65-e1-e2,j-i-f1-f2)-33-T[a,b]/U
  k=spare.argmax()
  return float(spare[k]),candidates[k]
 z=check(100000)
 if z[0]<0:return -999,z
 lo=-1;hi=20000
 while hi-lo>1:
  test=(lo+hi)//2
  if check(test)[0]<-1e-8:lo=test
  else:hi=test
 return lo,check(lo)
def hidden():
 rng=np.random.default_rng(2951)
 # Random two-dimensional legal tracks with zero speed in [t-h,t] and event point (0,0) assumed.
 n=4096
 for h in (0,1/3):
  t=rng.uniform(0,1,n);v=15
  intervals=np.stack([np.zeros(n),np.full(n,.5),np.ones(n)],1)
  left=np.maximum(t[:,None]-h-intervals,0)
  right=np.maximum(intervals-t[:,None],0)
  def unit():
   a=rng.uniform(0,2*np.pi,n);return np.column_stack([np.sin(a),np.cos(a)])*rng.uniform(.4,1,(n,1))
  pos=left[...,None]*unit()[:,None,:]*v+right[...,None]*unit()[:,None,:]*v
  dest=unit()*rng.uniform(10,80,(n,1))
  norm=lambda p:np.linalg.norm(p,axis=-1)
  p,q,r=pos.transpose(1,0,2);m=(p+r)/2
  err=norm(m-q)
  vals=extremum(norm(p-dest),norm(r-dest),norm(m-dest),v,h,err)
  for y,k in zip(vals,[0,1,-1]):
   assert (y<=norm(dest)/U+k*t+1e-9).all()
  wrong=vals[0]>norm(dest[rng.permutation(n)])/U
  assert wrong.sum()>1000
  print('geometric control',h,n,wrong.sum())
 # Directly shifted upper envelopes tight when primary trajectory is collinear, t=1/2, no stop.
 true=40
 a=np.full(n,40+7.5)
 for r in [0,.5,1,7.5]:
  score=extremum(a,a,a,15,0,r)[0]
  assert (score>=40/U-1e-10).all()
 assert np.allclose(score,40/U)
def straight():
 # lower bound of d for arbitrary common offset r from constant speed interpolants
 for q in [1,32,256]:
  v=ell(J[:-1],J[1:])
  A=dist[:-1];B=dist[1:]
  uncut=(A+B-v[:,None])/2
  best=np.inf
  for lag in range(32,67):
   # best possible by interval pair
   coarse=uncut[:-lag,:,None]+T+uncut[lag:,None,:]-(min(65,lag+1)-33)*U
   i,a,b=np.where(coarse<15)
   if len(i)==0:continue
   j=i+lag
   # separate minima subject to life
   def lower(ids,m,sign):
    t=np.arange(q)[None,:]/q
    d=np.maximum(A[ids,m,None]-v[ids,None]*(t+1/q),B[ids,m,None]-v[ids,None]*(1-t))
    return d.min(axis=1),(d+U*sign*(t+(1/q if sign<0 else 0))).min(axis=1)
   d1,f1=lower(i,a,1);d2,f2=lower(j,b,-1)
   z=np.maximum(d1+d2-U*(65-33),f1+f2-U*(lag-33))+T[a,b]
   best=min(best,min(z))
  assert best<15
  print('event departure required m',q,round(best*1852/2,3))
if __name__=='__main__':
 hidden()
 for v in [10,12,15,20]:
  for h in (0,1/3):print('affine',v,h,audit(v,h))
 straight()
