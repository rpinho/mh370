import os,sys,numpy as np
from pathlib import Path
from itertools import permutations
from functools import lru_cache
from scipy.optimize import linear_sum_assignment
from scipy.stats import theilslopes
root=Path(os.environ['MH_ROOT']).resolve()
sys.path[:0]=[str(root/k)for k in ['earlierarc','twocalls']]
import earlier as e,compare as c
def center(a):return a-a.mean(axis=-1,keepdims=True)
def coeff(t,y,l=None):
 if l is None:return (center(t)*center(y)).sum(axis=-1)/(center(t)**2).sum(axis=-1)
 x=t.copy();z=y.copy()
 for g in np.unique(l):
  w=l==g;x[w]=center(t[w]);z[...,w]=center(y[...,w])
 return (x*z).sum(axis=-1)/(x*x).sum(axis=-1)
def pairs(a,b):
 @lru_cache(None)
 def f(i,j):
  if i==len(a) or j==len(b):return 0,0.,()
  options=[f(i+1,j),f(i,j+1)]
  dif=abs(a[i]-b[j])
  if dif<=.1:
   n,u,p=f(i+1,j+1);options.append((n-1,u+dif,((i,j),)+p))
  return min(options)
 n,d,p=f(0,0);u=abs(a[:,None]-b)
 i,j=linear_sum_assignment(np.where(u<=.1,u,1e4));s=u[i,j];s=s[s<=.1]
 assert -n==len(s) and abs(s.sum()-d)<1e-7
 return p
def controls():
 rng=np.random.default_rng(54883);n=4096
 t=np.r_[np.arange(8)/6,np.arange(8)/6+2,7+10*np.arange(6),60+np.arange(6)/6]
 l=np.repeat(np.arange(4),[8,8,6,6]);offsets=rng.uniform(-6,6,(n,4))
 b=rng.uniform(-.15,.15,n)
 z=t*b[:,None]+offsets[:,l]
 assert max(abs(coeff(t,z,l)-b))<1e-10
 assert sum(abs(coeff(t,z)-b)<1.e-8)<5
 assert sum(abs(coeff(t,z[:,rng.permutation(len(t))],l)-b)<1.e-8)<5
 assert sum(abs(coeff(t,z,rng.permutation(l))-b)<1.e-8)<5
 assert max(abs(coeff(t,offsets[:,l],l)))<1e-9
 for _ in range(n):
  a=np.arange(5.)*.3;b=a+rng.uniform(-.08,.08,5)
  assert len(pairs(a,b))==5 and not pairs(a,b+2)
 assert len(pairs(np.array([0.,.06]),np.array([.055,.143])))==2
 print('4096 injected slopes and paired timing controls')
def load():
 rows=e.read('classes.csv');prior=e.read(root/'twocalls/calls.csv')
 assert len(rows)==len(prior)==80
 for a,b in zip(rows,prior):assert all(a[k]==v for k,v in b.items())
 return [np.array([func(i[k])for i in rows])for k,func in [('utc',c.stamp),('hz',float),('channel',str),('kind',str)]]
def measure():
 controls();t,y,h,l=load()
 p=pairs(t[h=='3730'],t[h=='373E']);out=[]
 for i,j in p:
  a=np.flatnonzero(h=='3730')[i];b=np.flatnonzero(h=='373E')[j]
  out.append(dict(i=a,j=b,delta_ms=1000*(t[a]-t[b]),class_a=l[a],class_b=l[b],a=y[a],b=y[b],difference=y[a]-y[b]))
 a=t[h=='3730'];b=t[h=='373E']
 d=abs(a[:,None]-b);nearest=[(i,int(j))for i,j in enumerate(d.argmin(axis=1))if d[i,j]<=.1]
 print('nearest',len(nearest),len(set(k for i,k in nearest)),sum(k in p for k in nearest))
 e.write('pairs',out);print('pairs',len(out),[r['difference']for r in out])
 out=[]
 for call,win in enumerate([t<0,t>0]):
  x,z,g,m=t[win],y[win],h[win],l[win]
  c1=coeff(x,z);c2=coeff(x,z,g);labels=np.char.add(g,m)
  c3=coeff(x,z,labels)
  design=np.column_stack([x-x.mean(),labels[:,None]==np.unique(labels)])
  assert abs(np.linalg.lstsq(design,z,rcond=None)[0][0]-c3)<1e-9
  w=m=='Report';assert w.sum()==6
  u,q=x[w],z[w];b=coeff(u,q)
  lo=[coeff(np.delete(u,j),np.delete(q,j))for j in range(6)]
  perm=coeff(u,np.asarray(list(permutations(q))))
  out.append(dict(call=call,all_s=c1,channel_s=c2,within_type_s=c3,status_s=b,theil_s=theilslopes(q,u).slope,lo_s=min(lo),hi_s=max(lo),permuted_extremes=int(sum(abs(perm)>=abs(b)-1.e-10)),pairs=720))
  print(out[-1])
 e.write('trends',out)
if __name__=='__main__':measure()
