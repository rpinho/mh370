from verify import *
from scipy.optimize import minimize as local
def center(ws):
 # Alternative objective using only time solutions on non-target tracks with a 10 pixel expanded mask
 sel=[0,1,5,6,7,8,9]
 f=lambda q:np.mean([closest(ws[j],q)[0]**2 for j in sel])
 return local(f,[534,503],method='Nelder-Mead').x
def stress():
 rng=np.random.default_rng(486)
 n=4096
 a=maketraces(np.loadtxt('nom.csv',delimiter=','))
 q=center(a)
 masks=pixels()
 for i in [2,3,4]:
  w=a[i]
  d,t=closest(w,q)
  p,x,y=K[i]
  pc=np.concatenate([masks[m]for m in ([9,3]if i==3 else [p])])
  tree=cKDTree(pc)
  keep=far(w)
  # compare fractional agreement to placements shifted until late windows intersect instead
  for s in [[t],[544,550]if i==2 else [408,409]if i==3 else [1867,1873]]:
   print('fixed translation',i+1,'times',np.round(s,2),'fraction within 3',end=' ')
   for ti in s:
    w1=w[keep]+q-project(w,ti)
    print(round(np.mean(tree.query(w1)[0]<=3),3),end=' ')
   print()
  q0=q+rng.uniform(-10,10,(n,2))
  hit=cKDTree(w).query(q0)[1]
  print('4096 center perturbations',i+1,hit.min(),hit.max())
  for name in ['tight','free4','aff']:
   w2=maketraces(np.loadtxt(name+'.csv',delimiter=','))
   c=center(w2)
   print('timing with detached fit',i+1,name,closest(w2[i],c).round(2))
  if i==4:assert hit.max()<1700
 # Alternate local reference at second visit
 for tol in [5,10,20,40]:
  allv=[]
  for j,w in enumerate(a):
   h=runs[j][:,3]
   r=-np.gradient(h)*60
   ids=np.where(np.linalg.norm(w-q,axis=1)<tol)[0]
   assert len(ids)>0
   allv.extend(r[ids+8])
  print('max +8 at',tol,max(allv))
 assert max(allv)<14600
if __name__=='__main__':stress()
