from refine import *
def search(k,m,ep,u,shift):
 T,v0,v1,q0,q1,d0,d1=u
 w=int(m[1])if m.startswith('s')else np.inf
 rho=4*np.sqrt(2)/w;z=.3048/w
 d,eps=variables(ep)
 # horizontal margin from derivative of normalized-vector map
 # ||Dn(A)-Dn(B)|| <= 3||A-B||/d², integrated along surface, plus vertical spread.
 def coeff(t,D,Q,V):
  h=Q[...,2].mean(1)+shift
  b,A,C=terms(*target,h,t,ep)
  D=D+10000.
  ht=np.ptp(Q[...,2],axis=1)+2
  du=(D*(1+Z/R)+ht)/d
  dw=2.6*D/R
  kmax=norm(C[:,:2])+uplink*(D*3*eps/d+(ht+D*Z/R)/d+dw*eps)
  zmax=uplink*(du+D/R)
  err=84*uplink*du
  Vh=norm(V[...,:2]);Vz=V[...,2]
  delta=err[:,None]+kmax[:,None]*(Vh+rho)+zmax[:,None]*(abs(Vz)+z)+C[:,2:]*z
  center=A[:,None]+C[:,2:]*Vz
  return (center-delta).min(1),(center+delta).max(1)
 L0,R0=coeff(0,d0,q0,v0);L1,R1=coeff(1,d1,q1,v1)
 # Difference bound local to each retained cell
 B,A,C=terms(*target,shift,0,ep)
 U=C[2]/uplink
 D=np.maximum(d0,d1)+10000
 disp=(D*(1+Z/R)+Z)/d+D/R
 hmax=norm(C[:2])+uplink*(D*3*eps/d+(Z+D*Z/R)/d+2.6*D/R*eps)
 dv=v0-v1;ds=710.;dr=4200.
 dh=uplink*((2*dr+ds)/d+eps*dr*2.6/R)
 dz=uplink*((dr+ds)/d+dr/R)
 change=norm(state(-30.584,ep)[1]-state(-30.584+delay,ep)[1])
 bias=(uplink+dn)*change+uplink*84*(dr+ds)/d+dn*84*ds/d
 slack=hmax[:,None]*(norm(dv[...,:2])+2*rho)+dh*(norm(v1[...,:2])+rho)+dz*(abs(v1[...,2])+z)+bias+2*(C[2]+uplink*disp[:,None])*z
 margin=uplink*disp[:,None]*abs(dv[...,2])+slack
 upper=(C[2]*dv[...,2]+margin).max(1)
 lower=(C[2]*dv[...,2]-margin).min(1)
 Lc=164-R0;Lc2=-20-R1
 cold=np.maximum.reduce([Lc,Lc2,L0-210,L1-26,138-upper,lower-230])
 warm=np.maximum.reduce([28-R0,-150-R1,L0-193,L1-9,132-upper,lower-230])
 H0=q0[...,2].min(1)+shift-1;H1=q1[...,2].min(1)+shift-1
 out=[]
 for cal in ['A','B','both']:
  for scale in [1,2]:
   val=residual([(H0,d0),(H1,d1)],ep,scale,cal)
   for name,stats in [('cold',cold),('warm',warm)]:
    j=np.argmin(np.maximum((val-10000.)*.005,stats))
    eligible=stats<=0
    out.append(dict(case=k,m=m,ep=ep,shift=shift,cal=cal,scale=scale,name=name,minHz=stats.min(),minTail=val[eligible].min(initial=99999.),tenMargin=np.maximum((val-10000.)*.005,stats)[j],phase=T[j,0],L0=L0[j],R0=R0[j],L1=L1[j],R1=R1[j],upper=upper[j],lower=lower[j]))
 return out
if __name__=='__main__':
 out=[]
 for k,p in data():
  for m in ('s1','s2','s4','pch','cub'):
   for ep in ('hermite','linear'):
    r=screen(k,p,m,ep)
    if r is None or not len(r[0]):continue
    for offset in [0,-500,500]:out.extend(search(k,m,ep,r,offset))
 save('joined',out)
 for scale in [1,2]:
  for cal in ['A','both']:
   for off in [0,-500,500]:
    s=[q for q in out if q['scale']==scale and q['cal']==cal and q['shift']==off]
    print(scale,cal,off,'case 3 4 5 6 10 min km',*[round(min((q['minTail']for q in s if q['case']==k),default=99999)/1000,4)for k in [3,4,5,6,10]])
    print('margin at 10',*[round(min((q['tenMargin']for q in s if q['case']==k),default=99999),4)for k in [3,4,5,6,10]])
