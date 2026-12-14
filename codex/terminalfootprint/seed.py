import os,sys
from pathlib import Path
TERMINAL=Path(os.environ.get('TERMINAL',os.environ['MH_ROOT']+'/terminalpressure')).resolve()
sys.path.insert(0,str(TERMINAL))
from screen import *
from scipy.integrate import solve_ivp
from math import sin,cos,sqrt,tan,pi,hypot
sys.path.insert(0,str(base/'finalheight'))
from path import atmosphere
def audit(row):
 r=next(a for a in refs()if (a['kind'],a['w'])==(row['kind'],row['w']))
 sec=int(row['sec']);atm=atmosphere(r['w'])
 l,a,b=np.deg2rad([float(row[k]) for k in ('flat','a','b')])
 rate=(b-a)/end;span=2*(a-l)/rate
 def ctl2(t):
  if t<-span:
   u=min(1.,(t+sec)/12.)
   return l*u*u*(3-2*u),l*u*(1-u)/2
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
 state=np.r_[initial(r,sec),0.]
 grids=[];paths=[]
 times=[-sec,-sec+12,-span,0.,end]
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

 assert abs(h[-1]-float(row['h1']))<.001 and abs(bf[-1]-float(row['f1']))<.001
 return dict(w=row['w'],kind=row['kind'],sec=sec,a=row['a'],b=row['b'],h=h[-1],x=x[-1],y=y[-1],ve=u[-1],vn=v[-1],V=V[j[-1]],sink=sink[j[-1]])
if __name__=='__main__':
 cases=[r for r in e.read(TERMINAL/'narrow.csv')if r['narrow']=='1']
 assert len(cases)==143
 with ProcessPoolExecutor(4)as pool:rows=list(pool.map(audit,cases,chunksize=5))
 e.write('starts',rows)
