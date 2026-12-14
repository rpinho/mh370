from timing import *
def screen(k,p,m,ep):
 T,v0,v1,q0,q1=interval(p,m)
 ref=gate(v0,v1,ep,55000,m)[1]
 if not np.any(ref):return None
 # subdivide feasible intervals only
 t=T[ref]
 y=np.unique((t[:,0,None]+np.linspace(0,1,65)*(t[:,-1:]-t[:,:1])).ravel())
 keep=np.isin(y,t[:,-1])
 a=t[:,0,None]+np.arange(64)/64*(t[:,-1:]-t[:,:1])
 b=a+(t[:,-1:]-t[:,:1])/64.
 T=np.stack([a,(a+b)/2,b],-1).reshape(-1,3)
 f,v,lo,hi=curve(p,m)
 def states(t):
  w=v(t);q=f(t)
  l,c,r=w.transpose(1,0,2)
  U=np.stack([l,2*c-.5*(l+r),r],1)
  if not m.startswith('s'):
   dt=(t[:,-1]-t[:,0])[:,None]/3
   q=np.stack([q[:,0],q[:,0]+l*dt,q[:,-1]-r*dt,q[:,-1]],1)
  return U,q
 v0,q0=states(T);v1,q1=states(T+delay)
 d0=1.01*norm(q0[...,:2]-p[-1,:2]).max(1)+812
 d1=1.01*norm(q1[...,:2]-p[-1,:2]).max(1)+812
 keep=gate(v0,v1,ep,55000,m)[1]
 return [r[keep] for r in [T,v0,v1,q0,q1,d0,d1]]
def refine(p,m,ep,states,shift):
 T,v0,v1,q0,q1,d0,d1=states
 w=int(m[1])if m.startswith('s')else np.inf
 rho=4*np.sqrt(2)/w;z=.3048/w
 d,eps=variables(ep)
 def coeff(t,D,Q,V):
  h=Q[...,2].mean(1)+shift
  b,A,C=terms(*target,h,t,ep)
  D=D+10000.
  dr=D+np.ptp(Q[...,2],axis=1)+2
  # Change of compensation cancellation vector via Hessian of normalization.
  # use universal derivative bound on (u-i) ≤2 displacement/d
  du=dr/d
  dw=2.6*D/R
  kmax=norm(C[:,:2])+uplink*(2*du+dw*eps)
  zmax=uplink*(du+D/R)
  err=84*uplink*du
  Vh=norm(V[...,:2]);Vz=V[...,2]
  delta=err[:,None]+kmax[:,None]*(Vh+rho)+zmax[:,None]*(abs(Vz)+z)+C[:,2:]*z
  center=A[:,None]+C[:,2:]*Vz
  return (center-delta).min(1),(center+delta).max(1)
 L0,R0=coeff(0,d0,q0,v0);L1,R1=coeff(1,d1,q1,v1)
 cold=(L0<=210)&(R0>=164)&(L1<=26)&(R1>=-20)
 warm=(L1<=9)&(R1>=-150)&(L0<=193)&(R0>=28)
 H0=q0[...,2].min(1)+shift-1;H1=q1[...,2].min(1)+shift-1
 out=[]
 for cal in ('A','both'):
  for scale in [1,2]:
   val=residual([(H0,d0),(H1,d1)],ep,scale,cal)
   for tag,mask in [('cold',cold),('warm',warm),('unrestricted',np.ones(len(H0),bool))]:
    if not mask.any():continue
    j=np.argmin(np.where(mask,val,np.inf))
    out.append(dict(case=k,ep=ep,method=m,shift=shift,cal=cal,scale=scale,mode=tag,lower=val[j],phase=T[j,0],L0=L0[j],R0=R0[j],L1=L1[j],R1=R1[j]))
 return out
if __name__=='__main__':
 out=[]
 for k,p in data():
  for m in ('s1','s2','s4','cub','pch'):
   for ep in ('linear','hermite'):
    u=screen(k,p,m,ep)
    if u is None or not len(u[0]):continue
    for h in [-500,0,500]:out.extend(refine(p,m,ep,u,h))
 save('refined',out)
 for scale in [1,2]:
  for cal in ['A','both']:
   for h in [0,-500,500]:
    for m in ['cold','warm','unrestricted']:
     sel=[q for q in out if q['mode']==m and q['shift']==h and q['cal']==cal and q['scale']==scale]
     print(scale,cal,h,m,*[round(min((q['lower']for q in sel if q['case']==k),default=99999),2)for k in (3,4,5,6,10)])
