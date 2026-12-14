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
 return dict(**{k:row[k] for k in ['w','kind','sec','flat','a','b']},h0=h[0],h1=h[1],x0=x[0],y0=y[0],kt0=V[j[0]]/K,kt1=V[j[1]]/K,sink0=sink[j[0]],sink1=sink[j[1]],b0=bt[0],b1=bt[1],f0=bf[0],f1=bf[1],dst=sc[0][0],alt=sc[1][0],freq=sc[2][0],M=max(m),CAS=max(cas),minload=min(n),maxload=max(n),CL=max(cl),err_m=err,passed=int(max(m)<.87 and max(cas)<330 and min(n)>=0 and max(n)<2 and max(cl)<1.2 and max(dt[0]for dt in sc[:3])<1))
if __name__=='__main__':
 cases=e.read('cases.csv')
 chosen=[]
 for r,sec,_,_ in args():
  z=[a for a in cases if a['w']==r['w']and a['kind']==r['kind'] and a['sec']==str(sec)and max(float(a[k]) for k in ['dst','alt','freq'])<=.85 and float(a['M'])<.865 and float(a['CAS'])<325 and float(a['CL'])<1.18]
  for kind in ['h0','kt0']:
   for fun in (min,max):
    a=fun(z,key=lambda a:float(a[kind]))
    if a not in chosen:chosen.append(a)
 with ProcessPoolExecutor(4)as pool:rows=list(pool.map(audit,chosen))
 e.write('checks',rows)
 z=[r for r in rows if r['passed']]
 print('checks',len(rows),'pass',len(z),'max energy error',max(r['err_m']for r in rows))
 for sec in ('120','240','360'):
  s=[r for r in z if r['sec']==sec]
  print(sec,len(s))
  for k in ['h0','h1','kt0','sink0','sink1','M','CAS','CL']:
   if s:print(k,min(r[k]for r in s),max(r[k]for r in s))
 assert max(r['err_m']for r in rows)<.1
