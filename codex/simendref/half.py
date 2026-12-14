from refine import *
def coef(t,D,Q,V,ep,shift):
 d,eps=variables(ep)
 h=Q[...,2].mean(1)+shift
 _,A,C=terms(*target,h,t,ep)
 D=D+10000.
 ht=np.ptp(Q[...,2],axis=1)+2
 du=(D*(1+Z/R)+ht)/d
 dw=2.6*D/R
 kerr=uplink*(D*3*eps/d+(ht+D*Z/R)/d+dw*eps)
 zmax=uplink*(du+D/R)
 err=84*uplink*du
 Vh=norm(V[...,:2]);Vz=V[...,2]
 return A[:,None]+C[:,2:]*Vz,C[:,:2],err[:,None]+kerr[:,None]*Vh+zmax[:,None]*abs(Vz),kerr,zmax,C[:,2]
def cut(k,m,ep,u,shift,save_val=True):
 T,v0,v1,q0,q1,d0,d1=u
 w=int(m[1])if m.startswith('s')else np.inf
 rho=4*np.sqrt(2)/w;z=.3048/w
 b0,c0,e0,r0,s0,g0=coef(0,d0,q0,v0,ep,shift)
 b1,c1,e1,r1,s1,g1=coef(1,d1,q1,v1,ep,shift)
 e0+=((norm(c0)+r0)*rho+(g0+s0)*z)[:,None]
 e1+=((norm(c1)+r1)*rho+(g1+s1)*z)[:,None]+norm(c0-c1)[:,None]*norm(v1[...,:2])
 cold=-np.inf;warm=-np.inf
 for a in np.arange(0,4.01,.1):
  b=b0-a*b1
  d=e0+a*e1+norm(c0)[:,None]*norm(v0[...,:2]-a*v1[...,:2])
  lo=(b-d).min(1);hi=(b+d).max(1)
  cold=np.maximum(cold,np.maximum(164-26*a-hi,lo-210-20*a))
  warm=np.maximum(warm,np.maximum(158-26*a+min((a-1)*17,(a-1)*130)-hi,lo-210-20*a-max((a-1)*17,(a-1)*130)))
 if not save_val:return cold,warm
 H0=q0[...,2].min(1)+shift-1;H1=q1[...,2].min(1)+shift-1
 out=[]
 for cal in ['A','both']:
  for scale in [1,2]:
   val=residual([(H0,d0),(H1,d1)],ep,scale,cal)
   for name,stats in [('cold',cold),('warm',warm)]:
    j=np.argmin(np.maximum((val-10000.)*.005,stats))
    eligible=stats<=0
    out.append(dict(case=k,m=m,ep=ep,shift=shift,cal=cal,scale=scale,name=name,minHz=stats.min(),minTail=val[eligible].min(initial=99999.),tenMargin=np.maximum((val-10000.)*.005,stats)[j],phase=T[j,0],timing=val[j],hz=stats[j]))
 return out
def run():
 out=[]
 for k,p in data():
  for m in ('s1','s2','s4','pch','cub'):
   for ep in ('hermite','linear'):
    r=screen(k,p,m,ep)
    if r is None or not len(r[0]):continue
    for offset in [0,-500,500]:out.extend(cut(k,m,ep,r,offset))
 save('planes',out)
 for scale in [1,2]:
  for cal in ['A','both']:
   for off in [0,-500,500]:
    s=[q for q in out if q['scale']==scale and q['cal']==cal and q['shift']==off]
    print(scale,cal,off,'case 3 4 5 6 10 min km',*[round(min((q['minTail']for q in s if q['case']==k),default=99999)/1000,4)for k in [3,4,5,6,10]])
    print('margin at 10',*[round(min((q['tenMargin']for q in s if q['case']==k),default=99999),4)for k in [3,4,5,6,10]])
if __name__=='__main__':run()
