from pathlib import Path
import os,sys,numpy as np
root=Path(os.environ['MH_ROOT'])
sys.path.insert(0,str(root/'fuelanchor'))
import calibrate as z
from calibrate import a,s,e,f
from runpf import w,C,model,mainleg
from scipy.integrate import cumulative_trapezoid as cum
from scipy.interpolate import CubicSpline
from contextlib import chdir
cal=z.early('smooth')[0]['Boeing']
G,K=e.G,e.K
def press(H):return 1013.25*(f.standard(H)/288.15)**(G/.0065/f.R)*np.exp(-np.maximum(H-11000,0)*G/(216.65*f.R))
h0=380*30.48;floor=290*30.48
def alt(t,rate):
 u=np.minimum(t/12,1)
 dist=rate*(12*(u**3-.5*u**4)+np.maximum(t-12,0.))
 left=h0-dist-floor
 return floor+np.where(left>=300,left,300*np.exp(np.minimum(0,(left-300)/300)))
def fields(x,y,t,H,wx):
 fn,lev=C.a.field(wx)
 raw=fn(np.column_stack([t,y,x]));P=press(H)
 j=np.searchsorted(-lev,-P)-1; ii=np.arange(len(j))
 b=np.log(lev[j]/P)/np.log(lev[j]/lev[j+1])
 T,E,N,Z=(raw[ii,j]*(1-b[:,None])+raw[ii,j+1]*b[:,None]).T
 return T,E,N,C.R*Z/(C.R-Z),P
def grad(q,t):return np.gradient(q,t,edge_order=2)
def track(r,main,sec,rate,slow,step,brake):
 t=np.linspace(f.end-sec,f.end,int(sec/step)+1)
 x,y,U,N=[np.interp(t,main[0],v)for v in main[1:]]
 H=alt(t-t[0],rate)
 T,u,n,h,P=fields(x,y,t,H,r['w'])
 if slow:
  v0=np.hypot(U[0]-u[0],N[0]-n[0])
  ratio=np.maximum(0,v0-420*K)/np.hypot(U,N)
  p=np.minimum((t-t[0])/180,1)
  fac=1-ratio*p*p*(3-2*p)
  U=U*fac;N=N*fac
 if brake:
  rsec=t-t[0]
  q=np.clip((rsec-6)/6,0,1)
  drop=.7*(np.minimum(6,rsec)+6*(q-q**3+.5*q**4))
  mult=1-drop/np.hypot(U,N)
  U=U*mult;N=N*mult
 for j in range(2):
  mid=lambda v:(v[:-1]+v[1:])*.5
  X,Y=e.move(x[0],y[0],mid(U)*step,mid(N)*step,mid(h))
  x=np.r_[x[0],X]; y=np.r_[y[0],Y]
  T,u,n,h,P=fields(x,y,t,H,r['w'])
 up=grad(h,t)
 V=np.sqrt((U-u)**2+(N-n)**2+up**2)
 acc=np.array([grad(U,t),grad(N,t),G+grad(up,t)])/G
 A=np.sum(acc*np.array([U-u,N-n,up]),axis=0)/V
 n2=np.sum(acc**2,axis=0)-A**2
 qS=.5*V**2*P*100/(f.R*T)*427.8
 path=(t,h,P,T,V,A,n2,qS)
 if t[0]>e.finish:
  m=e.finish+np.array([-1,0,1])
  xx,yy,uu,nn=[np.interp(m,main[0],v)for v in main[1:]]
  hh=fields(xx,yy,m,m*0+h0,r['w'])[3]
  state=xx[1],yy[1],hh[1],uu[1],nn[1],(hh[2]-hh[0])/2
 else:state=tuple(np.interp(e.finish,t,v) for v in [x,y,h,U,N,up])
 return path,state,(x,y,U,N,up,u,n)
