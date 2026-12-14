from reach import *
from pyproj import Transformer
def shortlist(T,a,h=1/3,meters=0,sec=0,v=15):
 stamp,xy,t,rows,prior,pos=get('J')
 R=dist(xy[:,None,:],marks)
 d,left,right=relax(R[:-1],R[1:],1,v,a,h,meters/1852,sec/3600)
 scenarios=[]
 for lag in range(1,68):
  full=65-d[:-lag,:,None]-d[lag:,None,:]
  free=lag-left[:-lag,:,None]-right[lag:,None,:]
  z=np.minimum(full,free)-T/U-33
  sel=np.argwhere(z>-.5)
  for i,f,l in sel:scenarios.append((z[i,f,l]*60,i,i+lag,f,l))
 return sorted(scenarios,reverse=True)
if __name__=='__main__':
 T,paths=allroutes(marks)
 for m,s in [(0,0),(10,0),(300,0),(0,1)]:
  out=shortlist(T,.1,meters=m,sec=s)
  print(m,s,len(out),out[:3])
# Rigorous dual distance lower bound from ECEF chord balls.
# lambda,mu vectors with ||lambda+mu||<=1 can differ between centers.
# Target S, ship point P, fix A,B. Then 
# ||S-P|| >= lambda.(S-A)+mu.(S-B)-|lambda|rA-|mu|rB.
from scipy.optimize import minimize
LL=Transformer.from_crs('EPSG:4979','EPSG:4978',always_xy=True)
def ecef(z):
 return np.array(LL.transform(z[:,0],z[:,1],np.zeros(len(z)))).T/1852
cert=[]
def event(A,B,S,V,acc,stay,sign,m,sec,tag):
 eps=sec/3600
 tau=V*1852/3600/acc/3600 if acc else 0
 def r(t):
  return V*np.maximum.reduce([np.zeros_like(t),t/2,t-tau/2])+m/1852
 pts=np.unique(np.clip([-eps,stay-eps,stay+tau-eps,1-tau+eps,1+eps],-eps,1+eps))
 ra=r(pts-stay+eps);rb=r(1-pts+eps)
 # Select promising subinterval by simple bound, then optimize dual to tighten.
 values=[];a=S-A;b=S-B
 for k in range(len(pts)-1):
  sub=slice(k,k+2)
  def score(w):
   l,u=w[:3],w[3:]
   mag=np.linalg.norm(l+u)
   fac=max(1,mag)*(1+1e-12)
   lower=(l@a+u@b-np.linalg.norm(l)*ra[sub]-np.linalg.norm(u)*rb[sub])/fac
   coeff=sign*pts[sub]
   return max(coeff-lower/U)
  x0=np.r_[a/np.linalg.norm(a)*(.5-sign*U/(2*V)),b/np.linalg.norm(b)*(.5+sign*U/(2*V))]
  vectors=[x0,np.r_[a/np.linalg.norm(a),0*a],np.r_[0*b,b/np.linalg.norm(b)]]
  if k+1<len(pts) and pts[k+1]>.34 and pts[k]<.97:
   answer=minimize(score,x0,method='Nelder-Mead',options={'maxiter':5000,'xatol':1e-10,'fatol':1e-11})
   vectors.append(answer.x)
  w=min(vectors,key=score)
  best=score(w)
  w=w/(max(1,np.linalg.norm(w[:3]+w[3:]))*(1+1e-12))
  cert.append([m,sec,*tag,sign,pts[k],pts[k+1],*w,best])
  values.append(best)
 return max(values)
def dual(T,m,s,a=.1):
 # Only cells that can reach zero even under the cheaper analytic screen are needed.
 stamp,xy,t,rows,prior,pos=get('J')
 x=ecef(xy);targets=ecef(marks)
 bounds=shortlist(T,a,meters=m,sec=s)
 results=[]
 @lru_cache(maxsize=None)
 def f(i,p,sign):
  return event(x[i],x[i+1],targets[p],15,a,1/3,sign,m,s,(i,p))
 for z,i,j,p,q in bounds:
  if z< -3:continue
  route=T[p,q]/U
  h=j-i-33-route+f(i,p,-1)+f(j,q,1)
  free=65-33-route+f(i,p,0)+f(j,q,0)
  results.append((i,j,p,q,z,h*60,free*60,60*min(z/60,h,free)))
 print('dual',a,m,s,[[round(float(x),6)for x in row]for row in results])
if __name__=='__main__':
 for m,s in [(0,0),(10,0),(300,0),(0,1),(100,0),(140,0),(142,0),(143,0),(0,18),(0,19),(0,20)]:dual(T,m,s)

if __name__=='__main__':
 with open('proof.csv','w')as f:
  writer=csv.writer(f);writer.writerow('meters sec hour mark sign start end a b c d e f bound'.split());writer.writerows(cert)
