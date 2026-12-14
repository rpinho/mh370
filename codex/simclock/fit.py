from model import *
from scipy.optimize import minimize
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
import csv
K=np.loadtxt('rough.csv',dtype=int,delimiter=',')
def matrix(aa,affine):
 x,y=aa.T
 z=np.zeros_like(x);u=z+1
 if not affine:return np.stack([np.stack([u,z,x,-y],1),np.stack([z,u,y,x],1)],1)
 return np.stack([np.stack([u,z,x,-y,z,z],1),np.stack([z,u,y,x,x,y],1)],1)
def far(w):
 return ((w[:,1]>=4)&(w[:,1]<746)&(np.linalg.norm(w-A,axis=1)>45))
def reg(a,p,x,y,aff=False,scale=18.95,fixed=False):
 a=a-a[-1]
 p=p[far(p)]
 tr=cKDTree(p)
 B=matrix(a,aff)
 c=np.r_[x,y,scale*np.cos(-.03),scale*np.sin(-.03)]
 if aff:c=np.r_[c,0.,0.]
 # matched colors may be hidden behind other paths
 fit=far(B@c)
 for cut in [22,12,6,4,3]:
  def f(beta):
   w=B[fit]@beta
   d=tr.query(w)[0]
   return cut*d/np.hypot(cut,d)
  if fixed:c[:2]=least_squares(lambda p:f(np.r_[p,c[2:]]),c[:2],max_nfev=30).x
  else:c=least_squares(f,c,max_nfev=35).x
 w=B@c
 d=cKDTree(p).query(w)[0]
 return w,c,np.quantile(d[fit],[.5,.8,.95]),float((d[fit]<3).mean())
def common(ws,excluded=-1):
 trees=[cKDTree(w)for j,w in enumerate(ws) if j!=excluded]
 def obj(a):return np.mean([t.query(a)[0]**2 for t in trees])
 return minimize(obj,A,method='Nelder-Mead').x
def project(w,t):
 return np.array([np.interp(t,np.arange(len(w)),z)for z in w.T]).T
def closest(w,q):
 a=w[:-1];v=np.diff(w,axis=0)
 frac=(((q-a)*v).sum(1)/(v*v).sum(1)).clip(0,1)
 d=np.linalg.norm(a+frac[:,None]*v-q,axis=1)
 j=np.argmin(d)
 return np.r_[d[j],j+frac[j]]
def groups(d,tol):
 sel=np.where(d<tol)[0]
 return [(int(a[0]),int(a[-1]))for a in np.split(sel,np.flatnonzero(np.diff(sel)>1)+1)if len(a)]
def report(ws,name):
 center=common(ws)
 print('shared',name,center.round(2))
 for i,w in enumerate(ws):
  q=common(ws,i)
  d,t=closest(w,q)
  print(i+1,'holdout',q.round(2),'min px,t',round(d,2),round(t,2),'intervals 10px',groups(np.linalg.norm(w-q,axis=1),10))
  for j,a,b in [(3,543.5,550.375),(4,408.25,409.25),(5,1866.375,1873.875),(5,1869.125,1873)]:
   if j==i+1:
    dist=np.linalg.norm(project(w,np.arange(a,b+.001,.125))-q,axis=1)
    print('freq',a,b,'dist',min(dist).round(2),max(dist).round(2))
def fit(name='nom',**kw):
 masks=pixels(limit=kw.pop('limit',78))
 ws=[];bs=[]
 for i,(p,x,y)in enumerate(K):
  w,b,q,r=reg(X[i],masks[p],x,y,**kw)
  ws.append(w);bs.append(b)
  print(name,i+1,'coef',b.round(3),'resid',q.round(2),'fit3',round(r,3),flush=True)
 report(ws,name)
 np.savetxt(name+'.csv',bs,fmt='%.8f',delimiter=',')
 return ws
if __name__=='__main__':
 fit()
 fit('aff',aff=True)
 fit('tight',limit=60)
 fit('free4',scale=16.8,fixed=True)
