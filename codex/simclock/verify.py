from fit import *
from scipy.signal import savgol_filter
from pathlib import Path
import pymupdf,hashlib
def check():
 assert hashlib.sha256(Path('boeing.zip').read_bytes()).hexdigest()=='e400ac73478dff8698cd344a69d7969804f6adb0eb2121d5cacd3b58d63111db'
 assert pymupdf.open('extract.pdf').extract_image(33)['image']==Path('chart33.jpg').read_bytes()
 rng=np.random.default_rng(295);ds=[]
 for i in range(4096):
  theta=rng.uniform(0,6.28);scale=rng.uniform(16,20)
  a=rng.normal(size=(8,2));x,y=rng.uniform(0,640,2)
  c=np.r_[x,y,scale*np.cos(theta),scale*np.sin(theta)]
  w=pts(a,[x,y,scale,theta])
  est=np.linalg.lstsq(matrix(a,False).reshape(-1,4),w.flatten(),rcond=None)[0]
  assert max(abs(est-c))<1e-7
  t=rng.uniform(.1,6.9)
  q=project(w,t)
  d,j=closest(w,q)
  assert abs(t-j)<1e-7 and d<1e-8
  assert closest(w,q+400)[0]>150
  ds.append(abs(closest(w[rng.permutation(8)],q)[1]-t))
 print('4096 transformations and crossings recovered, scrambled matches',sum(v<1.e-6 for v in ds))
 assert sum(v<1.e-6 for v in ds)<130
def maketraces(b):
 return [matrix(a-a[-1],len(c)==6)@c for a,c in zip(X,b)]
def globalfit(ws):
 # Approximate global minimization of summed squared distances over visible chart
 y,x=np.mgrid[0:826:2,0:1298:2]
 a=np.column_stack([x.ravel(),y.ravel()])
 trees=[cKDTree(w)for w in ws]
 scores=np.array([tree.query(a)[0]**2 for tree in trees])
 def est(use):
  z=scores[use].mean(0)
  j=z.argmin();start=a[j]
  def f(pt):return np.mean([closest(ws[i],pt)[0]**2 for i in use])
  q=minimize(f,start,method='Nelder-Mead')
  # continuous positions are within half the max one-second displacement of a vertex
  print('global',use,q.x.round(3),'rms',round(np.sqrt(q.fun),3),'second near miss rms beyond 40px',round(np.sqrt(z[np.linalg.norm(a-q.x,axis=1)>40].min()),3))
  return q.x
 return est(list(range(10))),est([0,1,5,6,7,8,9]),est([1,2,4,7,9])
def deduce(ws,sc):
 tlist=[]
 for i,w in enumerate(ws):
  d,t=closest(w,sc)
  v=runs[i][:,3]
  m=np.convolve((savgol_filter(v,9,2,deriv=1)*-60>1800).astype(int),np.ones(8),mode='valid')
  onset=np.flatnonzero(m>=8)[0]
  r=-np.gradient(v)*60
  q=np.rint(t).astype(int)
  off=np.linalg.norm(w-sc,axis=1)
  ok=np.flatnonzero((off<=40)&(np.arange(len(w))+8<len(w)-1))
  peak=max(r[ok+8]);ratewin=max(r[ok])
  branches=groups(off,40)
  print(i+1,'time',round(t,2),'onset',onset,'offset',round(onset-t+120,1),'rates',r[q],r[q+8],'max 40 at t,t+8',ratewin,peak,branches)
  tlist.append([i+1,t,d,t-120,onset,r[q],r[q+8],peak,min(off[abs(np.arange(len(w))-t)>60])])
 with open('clock.csv','w')as f:
  a=csv.writer(f,lineterminator='\n');a.writerow('case reference_s residual_px minus120_s onset_s rate_fpm plus8_fpm maxplus8_40px altvisit_px'.split())
  a.writerows(np.round(tlist,5))
def alternatives(ws,q):
 masks=pixels()
 for i in [2,3,4,9]:
  p,x,y=K[i]
  for j in [[p],([3,9]if i in [3,9]else list(range(10)))]:
   w,c,r,u=reg(X[i],np.concatenate([masks[k] for k in j]),x,y)
   print('other masks',i+1,j,closest(w,q).round(2),r.round(2))
  if i in [3,9]:
   w,c,r,u=reg(X[i],masks[12-p],x,y)
   print('swap',i+1,closest(w,q).round(2),r.round(2))
 for j,start,stop in [(3,543.5,550.375),(4,408.25,409.25),(5,1866.375,1873.875),(5,1869.125,1873.0)]:
  w=ws[j-1]
  for offset in [-8.027,0,8.027]:
   r=project(w,np.arange(start,stop+.01,.125)+offset)
   print('test',j,start,offset,np.linalg.norm(r-q,axis=1).min().round(2))
def random(ws,q):
 rng=np.random.default_rng(817)
 n=4096
 dist=np.linalg.norm(np.array([w[np.argmin(np.linalg.norm(w-q,axis=1))]-q for w in ws]),axis=1)
 u=np.zeros((n,len(ws)))
 for j,w in enumerate(ws):
  # independent shifts over magnitude 10..50px, held-out clock from other curves
  delta=rng.uniform(10,50,n);ang=rng.uniform(0,2*np.pi,n)
  qshift=q+delta[:,None]*np.stack([np.cos(ang),np.sin(ang)],axis=1)
  u[:,j]=cKDTree(w).query(qshift)[0]
 print('random',sum((u*u).sum(1)<=(dist*dist).sum()),'drifted local fit as good',np.sum(u<=dist,0))
 assert not np.any((u*u).sum(1)<=(dist*dist).sum())
if __name__=='__main__':
 check()
 ws=maketraces(np.loadtxt('nom.csv',delimiter=','))
 q,a,b=globalfit(ws)
 deduce(ws,a)
 random(ws,a)
 alternatives(ws,a)
