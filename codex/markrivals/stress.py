from pathlib import Path
import numpy as np,csv,os,sys
home=Path.cwd()
os.chdir('../../markgrid/src')
sys.path.insert(0,str(Path.cwd()))
import grid as G
os.chdir(home)
A,B,C,P=[G.grid[k].astype(float) for k in ['pod_atsb','pod_oi18','pod_oi2526','pod_total_ind']]
# synthetic test of missing A union C bounds
a,b,c=np.random.default_rng(47).random((3,4096,12))
base=(1-a)*(1-b)*(1-c)
m=(1-a)*(1-c)
assert np.all(np.maximum(base.mean(1),1-a.mean(1)-c.mean(1))<=m.mean(1))
assert np.all(np.minimum.reduce([1-a.mean(1),1-c.mean(1),base.mean(1)+b.mean(1)])>=m.mean(1))
lo=np.maximum(1-P,1-A-C)
hi=np.minimum.reduce([1-A,1-C,1-P+B])
assert np.max(lo-hi)<1e-6
for label in ['45_75','45_90']:
 pre=G.score(G.A,np.load('../../markflowpath/src/'+label+'.npy'))[0]
 x=G.blocks(pre*(1-P))
 assert np.unravel_index(x.argmax(),x.shape)==(63,15)
 print(label)
 for i,j in ((63,15),(39,8),(43,8)):
  a,b,d=[G.blocks(pre*m)[i,j]/x.max() for m in [1-P,lo,hi]]
  print('block',i,j,'ratio vs leader now, without 2018 low, high',a,b,d)
  if i==43:
   assert abs(d-b)<1e-6 and b>1
   print('pair crossover fraction 2018 contribution retained',(b-1)/(b-a))
