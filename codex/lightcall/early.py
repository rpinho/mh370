import os,sys
from pathlib import Path
from contextlib import chdir
import numpy as np
from scipy.optimize import root
from concurrent.futures import ProcessPoolExecutor
base=Path(os.environ['MH_ROOT']).resolve()
sys.path[:0]=[str(base/'lightkin'),str(base/'lightwind')]
with chdir(base/'lightkin'):import light as L
import wind as W
h=W.h
cols=['R1_tas','R1_mach','R2_tas','R2_mach']
def fit(x,y,out,hd,sm,n=513):
 def p(z):return z[0],out,hd,z[1],sm
 def f(z):
  X,Y=L.walk([W.t0],p(z),h,n=n)
  return (X[0]-x)*1e5,(Y[0]-y)*1e5
 z=root(f,[475.,-1400.],tol=1e-10)
 assert np.linalg.norm(z.fun)<.001 and L.start<z.x[1]<W.t0-L.dt
 return p(z.x)
def inject(i):
 rng=np.random.default_rng(1707+i);sm=i%2
 u,v,hd,t=rng.uniform([390.,390.,178.,-1560.],[540.,540.,194.,-1200.])
 X,Y=L.walk([W.t0],(u,v,hd,t,sm),h,n=198)
 a,_,_,b,_=fit(X[0],Y[0],v,hd,sm,157)
 return X[0],Y[0],abs(a-u),abs(b-t)
def solve(q):
 r,c,sm=q;x,y=map(float,(r['x'],r['y']));env,kind=c.split('_')
 xx=W.line(-37.75)[0]
 az=W.g.inv(x,y,xx,-37.75)[0]
 lat=y*L.rad;R=W.e.earth/(1-W.e.e2*np.sin(lat)**2)**.5;M=(1-W.e.e2)*R**3/W.e.earth**2
 hd=np.arctan2((1+h/R)*np.sin(az*L.rad),(1+h/M)*np.cos(az*L.rad))/L.rad%360
 T,U,V,_=W.met(env,np.array([W.t0]),np.array([x]),np.array([y]))
 s=float(r[c+'_480_control'])
 out=W.inversion(U,V,hd*L.rad,s*(np.sqrt(1.4*287.05287*T)if kind=='mach' else L.K))[0]/L.K
 p=fit(x,y,out,hd,sm)
 t=np.r_[-1914.096,-1905.096,L.call,W.t0]
 X,Y=L.route(t,p,h)
 gap=L.g.inv(X[-1],Y[-1],x,y)[2]
 assert gap<1
 v,a=L.velocity(t,p);H=np.full_like(t,h)
 delays=L.timing(t[:2],X[:2],Y[:2],H[:2])-[12500,12480]
 df=L.dop(t,X,Y,H,v,a,np.r_[9,9,L.call*0+8,0])[:-1]-np.r_[144,143,L.fobs]
 k=int(min(p[:2])>=390 and max(p[:2])<=540 and abs(296-hd)*(1+.5*sm)/L.dt<1.5)
 z=max(max(abs(df[:3]))/7,max(abs(delays))/29)
 return dict(i=int(r['i']),model=c,smooth=sm,inbound=p[0],outbound=out,exit_track=hd,begin=p[3],gap_m=gap,first=delays[0],second=delays[1],freq1=df[0],freq2=df[1],call=df[2],allcall=max(abs(df[2:])),speed=k,worst=z,pass1=int(k and z<=1),pass2=int(k and z<=2))
if __name__=='__main__':
 with ProcessPoolExecutor(5)as pool:
  a,b,s,t=np.array(list(pool.map(inject,range(4096),chunksize=32))).T
  dist=W.g.inv(a,b,np.roll(a,5),b)[2]
  print('4096 injected',s.max(),t.max(),'scrambled x median distance',np.median(dist),'under 1m',sum(dist<1),flush=True)
  assert s.max()<.01 and t.max()<.01 and sum(dist<1)<4
  rs=[r for r in W.e.read(base/'displaced'/'displaced.csv')if max(float(r[c+'_480_max_delay'])for c in cols)<=58]
  assert len(rs)==127
  rows=list(pool.map(solve,[(r,c,sm)for r in rs for sm in (0,1)for c in cols],chunksize=5))
  W.e.write('early',rows)
 print('max gap',max(r['gap_m']for r in rows))
 for sm in [0,1]:
  t=[r for r in rows if r['smooth']==sm]
  for k in ['speed','pass1','pass2']:
   a=np.array([r[k]for r in t]).reshape(-1,4)
   print(sm,k,'origin',a[0],'others',a[1:].sum(axis=0),'all',a[1:].all(axis=1).sum())
  for r in t[:4]:print(sm,r['model'],*[round(float(r[k]),4)for k in ('inbound','outbound','exit_track','begin','freq1','freq2','call','allcall','worst')])
