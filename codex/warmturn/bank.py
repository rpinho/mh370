import os,sys
sys.path.insert(0,os.path.join(os.environ["MH_ROOT"],"terminalfootprint"))
from propagate import *
from scipy.integrate import solve_ivp
import math
def direct(arg):
 j,r,m,duration,dt=arg
 change=duration-60
 t0=8.027
 h,x,y,u,v,a,b=[float(r[k])for k in ('h','x','y','ve','vn','a','b')]
 rate=(b-a)/end*D
 atm=atmosphere(r['w'])
 def met(t,x,y,h):return atm(t+t0,x,y,h/(1+h/c.R))
 def control(t):
  if t<1:return b*D+rate*t*(1-t/2),rate*(1-t),0
  late=b*D+.5*rate
  if m=='steep':return late,0,0
  k=int(m[4:]) if m.startswith("fast") else 45 if m=='shallow'else 30
  diff=(7 if m=='shallow'else 5.6)*D-late
  a=max(0,min(1,(t-1)/k));u=max(0,min(1,(t-1-k)/12,(85+k+change-t)/12))
  phi={'left':-25,'right':25}.get(m,0)*D*.5*(1-math.cos(math.pi*u))
  return late+diff*a*a*(3-2*a),diff*6*a*(1-a)/k,phi
 def deriv(t,s,stats=False):
  h,x,y,u,v,W=s
  P,T,wx,wy=met(t,x,y,h)
  g,dg,phi=control(t)
  dh=-math.hypot(u-wx,v-wy)*math.tan(g)
  E=math.sqrt(1-e.e2*math.sin(y*D)**2)
  dx=u/(e.earth/E+h)/math.cos(y*D)/D;dy=v/(e.earth*(1-e.e2)/E**3+h)/D
  eps=.002
  _,_,W2,N2=met(t+eps,x+eps*dx,y+eps*dy,h+eps*dh)
  angle=math.atan2(u-wx,v-wy);A=math.sin(angle);B=math.cos(angle)
  V=math.hypot(u-wx,v-wy)/math.cos(g)
  shear=(A*(W2-wx)+B*(N2-wy))/eps
  n=math.cos(g)+(math.sin(g)*shear-V*dg)/G
  lift=n/math.cos(phi)
  q=.5*P*100*V**2*427.8/(287.05287*T*174369*G)
  drag=.034*q+.051*lift**2/q
  tang=G*(n*math.sin(g)-drag*math.cos(g));lat=G*n*math.tan(phi)
  if stats:
   mach=V/math.sqrt(T*1.4*287.05287)
   cas=340.294*math.sqrt(5*((1+P/1013.25*((1+.2*mach**2)**3.5-1))**(2/7)-1))/K
   return mach,cas,lift,lift/q,V
  return dh,dx,dy,tang*A+lat*B,tang*B-lat*A,V*(drag+shear*math.cos(g)/G)
 def sea(t,s):return s[0]
 def speed(t,s):return 330.001-deriv(t,s,True)[1]
 sea.terminal=speed.terminal=True
 sol=solve_ivp(deriv,[0,1400],[h,x,y,u,v,0],rtol=5e-9,atol=1e-9,method='DOP853',max_step=dt,events=[sea,speed],dense_output=True)
 assert sol.success and sol.status==1
 tt=np.unique(np.r_[np.arange(0,sol.t[-1],.5),sol.t[-1],sol.t])
 z=sol.sol(tt)
 M,CAS,n,cl,V=np.array([deriv(t,s,True)for t,s in zip(tt,z.T)]).T
 energy=z[0]+z[5]+V**2/(2*G)
 err=max(abs(energy-energy[0]))
 valid=int(len(sol.t_events[0])==1 and max(M)<=.87 and max(CAS)<=330 and max(n)<=2 and min(n)>=0 and max(cl)<=1.2)
 return dict(duration=duration,i=j,w=r['w'],kind=r['kind'],sec=r['sec'],mode=m,passed=valid,time=tt[-1],height=z[0,-1],lon=z[1,-1],lat=z[2,-1],M=max(M),CAS=max(CAS),CL=max(cl),n_min=min(n),n_max=max(n),err=err)

def choose():
 rows=e.read(base/'hotwater/starts.csv')
 mapped=e.read(base/'hotwater/mapped.csv')
 ix={int(r['i']) for r in mapped}
 assert len(ix)==133 and len(mapped)==399
 out=[]
 for kind in ['tas','mach']:
  a=sorted([i for i in ix if rows[i]['kind']==kind],key=lambda i:(float(rows[i]['h']),i))
  out.extend([a[j] for j in np.rint(np.linspace(0,len(a)-1,7)).astype(int)])
 assert len(set(out))==14
 return out,rows
if __name__=='__main__':
 from overlay import assess
 ids,rows=choose()
 print(ids)
 jobs=[(j,rows[j],m,d,4.) for j in ids for m in ['left','right'] for d in sorted([*range(0,121,10),59,61])]
 with ProcessPoolExecutor(4) as pool:
  out=list(pool.map(direct,jobs,chunksize=3))
  e.write('all',out)
  assess(out,'mapped')
  ref=list(pool.map(direct,[(*j[:-1],1.)for j in jobs if j[3] in [0,60,120]],chunksize=2))
  e.write('refined',ref)
