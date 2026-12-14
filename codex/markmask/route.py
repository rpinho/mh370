from track import *
from scipy.optimize import minimize_scalar,brentq
from functools import lru_cache
M=np.loadtxt('centroids.csv',skiprows=1,delimiter=',')[:,1:]
J=load('J')[0]
U=3.665
def ell(p,q):
 a,b=np.broadcast_arrays(p,q)
 return np.asarray(G.inv(a[...,0].ravel(),a[...,1].ravel(),b[...,0].ravel(),b[...,1].ravel())[2]).reshape(a.shape[:-1])/1852
def route():
 q=ell(M[:,None,:],M)
 @lru_cache(maxsize=None)
 def rec(i,j,mask):
  if mask==0:return q[i,j]
  return min(q[i,m]+rec(m,j,mask^(1<<m)) for m in range(10)if mask&(1<<m))
 return np.array([[rec(i,j,1023^(1<<i)^(1<<j)) if i!=j else np.inf for i in range(10)]for j in range(10)])
T=route();dist=ell(J[:,None,:],M)
mid=midpoint(J[:-1],J[1:])
C=ell(mid[:,None,:],M)
def witness(idx,mark,V):
 A,B=J[idx:idx+2];S=M[mark]
 azi,_,length=G.inv(*A,*S)
 q=lambda r:np.array(G.fwd(*A,azi,1852*r)[:2])
 r=brentq(lambda r:r+float(ell(B,q(r)))-V*(2/3-1e-7),0,10)
 t0=r/V;t1=t0+1/3
 point=q(r)
 def error(t):
  pos=G.fwd(*A,G.inv(*A,*B)[0],1852*float(ell(A,B))*t)[:2]
  return float(ell(point,pos))*1852
 assert t0<.5<t1
 return [idx,mark,round(t0,7),round(t1,7),round(error(.5),3),round(minimize_scalar(error,bounds=(t0,t1),method='bounded').fun,3),round(max(error(t0),error(t1)),3),round(float(ell(point,S)),6)]
def coarse(V,stay):
 # d to mark bounded below by two cone distances. Cover duration and endpoints generously.
 L=np.maximum(0,np.maximum(dist[1:]-V,dist[:-1]-V*(1-stay)))
 L=np.maximum(L,(dist[1:]+dist[:-1]-V)/2)
 cases=[]
 for lag in range(32,67):
  value=min(lag+1,65)-33-(L[:-lag,:,None]+T+L[lag:,None,:])/U
  for i,j,k in np.argwhere(value>=0):cases.append((i,i+lag,j,k))
 return np.array(cases)
def exposure(V,stay,cases,r,width=32):
 # Probe at dyadic temporal cells (all endpoints included). Drop only certified impossible cells.
 i,j,x,y=cases.T
 u=np.zeros(len(i),dtype='i8');v=u.copy()
 def minimum(index,site,start,end):
  frommid=np.maximum(.5-start,np.maximum(end-.5-stay,0))
  return np.maximum.reduce([dist[index,site]-V*np.maximum(end-stay,0),dist[index+1,site]-V*(1-start),C[index,site]-r/1852-V*frommid,np.zeros(len(end))])
 q=1
 while True:
  p=minimum(i,x,u/q,(u+1)/q)
  s=minimum(j,y,v/q,(v+1)/q)
  rem=np.minimum(65,j-i+(v+1-u)/q)-33-(p+s+T[x,y])/U
  possible=(rem>=-1e-9)&((j-i)*q+v-u-1<=65*q)
  if not possible.any():return False
  if q>=width or possible.sum()>12000:return True
  i,j,x,y,u,v=[np.repeat(a[possible],4) for a in (i,j,x,y,u,v)]
  u=u*2+np.tile([0,0,1,1],possible.sum());v=v*2+np.tile([0,1,0,1],possible.sum())
  q*=2
def main():
 for i,m in [(497,9),(562,3)]:print('stop',witness(i,m,15))
 print('shortest',T.min())
 for V in [10,12,15,20]:
  for stay in [0,1/3]:
   args=(V,stay,coarse(V,stay))
   for w in [32,2048]:
    if not len(args[-1])or not exposure(*args,30000,width=w):
     print(V,stay,w,'impossible with no midpoint cap');continue
    lo=-1;hi=30000
    while hi-lo>1:
     j=(hi+lo)//2
     if exposure(*args,j,width=w):hi=j
     else:lo=j
    print(V,round(stay*60),len(args[-1]),w,'excluded m',lo)
if __name__=='__main__':main()
