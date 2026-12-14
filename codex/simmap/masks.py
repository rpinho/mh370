from geo import *
from functools import lru_cache
R=6.3e6;Z=14000.
cent=np.array([[18400,18380],[18422,18387]],float)
sigma=np.array([[63,43],[94,30]],float)
def margins(b):
 # b has last axis request, ack. Return calibrated standardized signed residuals.
 w=(b[...,None,:]-cent)/sigma
 z=(w*sigma[:,::-1]).sum(-1)/norm(sigma)
 return np.concatenate([w,z[...,None]],axis=-1)
def coarse(t,q,r,u,v,model,ep):
 S,d,eps=vars(ep)
 # Global elevation at 1 or 2-scale ±500 μs, incl height offsets.
 def projection(i):
  sat,_=S[i]
  l=(18400+495679-500)*C/2e6-norm(sat-ground);h=l+1000*C/2e6
  def proj(r,D):return (norm(sat)**2-D*D-r*r)/(2*r*D)
  return uplink*(proj(6392137.,h)-.0035),uplink*(proj(6356000.,l)+.0035)
 lo,hi=projection(0);lo1,hi1=projection(1)
 assert lo>3.34 and hi<3.60
 dr=4200;ds=710
 dh=uplink*((2*dr+ds)/d+eps*2.6*dr/R);dz=uplink*((dr+ds)/d+dr/R)
 fv=(uplink+dn)*.4+uplink*84*(dr+ds)/d+dn*84*ds/d
 assert norm(S[0][1]-S[1][1])<=.4 and norm(S[0][0]-S[1][0])<ds
 width=int(model[1])if model[0]=='s'else np.inf
 rho=4*np.sqrt(2)/width;z=.3048/width
 diff=u-v
 slack=uplink*eps*(norm(diff[...,:2])+2*rho)+dh*(norm(v[...,:2])+rho)+dz*(abs(v[...,2])+z)+fv+2*hi*z
 high=(np.maximum(lo*diff[...,2],hi*diff[...,2])+slack).max(1)
 low=(np.minimum(lo*diff[...,2],hi*diff[...,2])-slack).min(1)
 return (high>=132)&(low<=230)
@lru_cache(None)
def cells(ep):
 parts=[]
 for k,p in data():
  for m in ('s1','s2','s4','cub','pch'):
   T,u,v,q,r=interval(p,m)
   assert max(norm(q-r).ravel())<3400
   keep=coarse(T,q,r,u,v,m,ep)
   if not np.any(keep):continue
   q=q[keep].copy();r=r[keep].copy()
   q[...,:2]-=p[-1,:2];r[...,:2]-=p[-1,:2]
   if q.shape[1]==3:
    def elevate(a):return a[:,:1]+(a[:,2:]-a[:,:1])*np.arange(4)[None,:,None]/3
    q=elevate(q);r=elevate(r)
   parts.append((np.full(sum(keep),k),np.full(sum(keep),m),T[keep],np.stack([u[keep],v[keep]],1),np.stack([q,r],1)))
 return [np.concatenate(q)for q in zip(*parts)]
def radius(Q):return norm(Q[...,:2]).max(-1)*1.01+12
def necessary(pos,ep,tail=2000.,pad=0.,shift=0.,scale=1,base=None):
 k,m,T,V,Q=cells(ep)if base is None else base
 D=radius(Q)+tail+pad
 S,d,eps=vars(ep)
 B=[];L=[];U=[]
 width=np.array([int(w[1])if w.startswith('s')else np.inf for w in m])
 for i in [0,1]:
  x,y=pos; b,f,c=terms(x,y,0.,i,ep)
  dr=D[:,i];delta=(dr+Z)/d+dr/R
  lo=c[2]-uplink*delta;hi=c[2]+uplink*delta
  h=Q[:,i,:,2]+shift; hmin=h.min(1)-1;hmax=h.max(1)+1
  assert max(dr)<40000 and min(lo)>3.15
  rise=np.sqrt(1-(lo/uplink)**2)*dr*(1+Z/R)
  slope=c[2]/uplink
  B.append(np.stack([b-(rise+hmax*slope+Z**2/d)*2e6/C,b+(rise-hmin*slope+Z**2/d)*2e6/C],-1))
  v=V[:,i];dh=(3*dr*eps/d+2*Z/d+dr*2.6/R*eps)*uplink
  slack=uplink*84*(dr+Z)/d+hi*.3048/width+(norm(c[:2])+dh)*(norm(v[...,:2]).max(-1)+4*np.sqrt(2)/width)
  L.append(f+np.minimum(lo[:,None]*v[:,:,2],hi[:,None]*v[:,:,2]).min(-1)-slack)
  U.append(f+np.maximum(lo[:,None]*v[:,:,2],hi[:,None]*v[:,:,2]).max(-1)+slack)
 lo,hi=np.stack(B,-1).transpose(1,0,2)
 bmin=np.maximum(margins(lo),-margins(hi)).max(-1)
 cold=(L[0]<=210)&(L[1]<=26)&(U[0]>=164)&(U[1]>=-20)
 hot=(L[0]<=193)&(L[1]<=9)&(U[0]>=28)&(U[1]>=-150)&(U[0]-L[1]>=132)&(L[0]-U[1]<=230)
 allowed=cold|hot
 return bmin,allowed
def run():
 rows=[]
 for ep in ['linear','hermite']:
  k,m,T,V,Q=cells(ep)
  print(ep,'n',len(k),'range',radius(Q).max(),'cases',np.unique(k,return_counts=True))
  for tag,group,x,y in sites():
   for tail,pad,shift in [(2000,0,0),(0,0,0),(2000,1000,0),(5000,0,0),(2000,0,-500),(2000,0,500)]:
    bm,ok=necessary((x,y),ep,tail,pad,shift)
    r=bm[ok]
    rows.append(dict(ep=ep,name=tag,group=group,tail=tail,pad=pad,shift=shift,A=r[:,0].min(),B=r[:,1].min(),both=r.max(1).min(),nA=np.sum(r[:,0]<=1),nB=np.sum(r[:,1]<=1),nAB=np.sum(r.max(1)<=1)))
 save('screen',rows)
 for tail,pad,shift in [(2000,0,0),(0,0,0),(2000,1000,0),(5000,0,0),(2000,0,-500),(2000,0,500)]:
  z=[q for q in rows if q['tail']==tail and q['pad']==pad and q['shift']==shift]
  for mode in ['A','B','both']:
   print(tail,pad,shift,mode,'pass',sorted(set(q['name']for q in z if q[mode]<=1)),'closest',min((q[mode],q['name'])for q in z))
if __name__=='__main__':run()
