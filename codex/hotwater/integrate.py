from join import *
from scipy.interpolate import CubicHermiteSpline
from scipy.integrate import solve_ivp
from math import sin,cos,sqrt,tan,pi,hypot
sys.path.insert(0,str(root/'finalheight'))
from path import atmosphere
c=C;end=sc.end;scores=sc.scores
def audit(row,s0):
 sec=120;atm=atmosphere('R1')
 l,a,b=np.deg2rad([float(row[k]) for k in ('flat','a','b')])
 rate=(b-a)/end;span=2*(a-l)/rate
 tau=float(row['tau'])
 Herm=CubicHermiteSpline([-120,-120+tau],[s0['gamma'],l],[s0['dg'],0])
 def ctl2(t):
  if t<-120+tau:return float(Herm(t)),float(Herm(t,1))
  if t<-span:return l,0.
  if t<0:return l+rate*(t+span)**2/(2*span),rate*(t+span)/span
  return a+rate*t,rate
 def met(t,x,y,h):
  return atm(t,x,y,h/(1+h/c.R))
 def ode(t,state,stats=False):
  h,x,y,u,v,work=state
  g,gd=ctl2(t);P,T,wx,wy=met(t,x,y,h)
  ah=u-wx;bh=v-wy;speed=hypot(ah,bh)/cos(g);ah/=speed*cos(g);bh/=speed*cos(g)
  dh=-speed*sin(g)
  d=sqrt(1-e.e2*sin(y*D)**2);dx=u/(h+e.earth/d)/cos(y*D)/D;dy=v/(h+e.earth*(1-e.e2)/d**3)/D
  eps=.005
  _,_,we,wn=met(t+eps,x+dx*eps,y+dy*eps,h+dh*eps)
  shear=((we-wx)*ah+(wn-wy)*bh)/eps
  lift=cos(g)+(shear*sin(g)-speed*gd)/G
  q=.5*P*100/(287.05287*T)*speed**2*427.8/174369/G
  drag=.034*q+.051*lift**2/q
  tang=G*(lift*sin(g)-drag*cos(g))
  if stats:
   M=speed/sqrt(1.4*287.05287*T)
   return M,c.a.kcas(M,P),lift,lift/q,speed,-dh
  return [dh,dx,dy,tang*ah,tang*bh,speed*(drag+shear*cos(g)/G)]
 state=np.r_[begin(s0),0.]
 grids=[];paths=[]
 times=[-sec,-sec+tau,-span,0.,end]
 for left,right in zip(times,times[1:]):
  t=np.linspace(left,right,int(np.ceil((right-left)*8))+1)
  z=solve_ivp(ode,[left,right],state,t_eval=t,method='DOP853',max_step=1.5,rtol=1e-10,atol=1e-11)
  assert z.success
  grids.append(t);paths.append(z.y)
  state=z.y[:,-1]
 t=np.concatenate(grids);Z=np.hstack(paths);j=np.searchsorted(t,[0,end])
 m,cas,n,cl,V,sink=np.array([ode(ti,zi,True)for ti,zi in zip(t,Z.T)]).T
 energy=Z[0]+Z[5]+V**2/(2*G)
 err=np.max(abs(energy-energy[0]))
 h,x,y,u,v=Z[:5,j]
 t=t[j]+c.t1
 bt=e.timing(t,x,y,h)
 bf=e.frequency(t,x,y,h,np.hypot(u,v)/K,np.arctan2(u,v)/D,-38,down=sink[j])
 sc=scores(*[np.array([item]) for item in [*bt,*bf]])
 assert abs(sink[0]+s0["up"])<1e-8 and abs(ctl2(-120)[0]-s0["gamma"])<1e-12 and abs(ctl2(-120)[1]-s0["dg"])<1e-12
 extra=dict(east1=u[1],north1=v[1],x1=x[1],y1=y[1],g1=b,dg1=rate,tight=int(max(d[0] for d in sc[:3])<=.5))
 return dict(**extra,**{k:row[k] for k in ['id','tau','i','flat','a','b']},h0=h[0],h1=h[1],x0=x[0],y0=y[0],kt0=V[j[0]]/K,kt1=V[j[1]]/K,sink0=sink[j[0]],sink1=sink[j[1]],b0=bt[0],b1=bt[1],f0=bf[0],f1=bf[1],dst=sc[0][0],alt=sc[1][0],freq=sc[2][0],M=max(m),CAS=max(cas),minload=min(n),maxload=max(n),CL=max(cl),err_m=err,passed=int(max(m)<.87 and max(cas)<330 and min(n)>=0 and max(n)<2 and max(cl)<1.2 and max(dt[0]for dt in sc[:3])<1))
