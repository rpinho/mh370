"""Second solver in airspeed/air direction coordinates. Accumulate drag and wind work."""
from descent import *
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicHermiteSpline
from functools import lru_cache
import math as m
loss0=T1
@lru_cache(None)
def atmosphere(prod):
 fn,lev=met.field(prod)
 # Bilinear position, linear time, linear in geopotential height and log pressure.
 d=fn.values[1:,:,:,:,:].transpose(1,2,3,4,0)
 lat=fn.grid[1];lon=fn.grid[2]
 if lat[1]<lat[0]:d=d[::-1];lat=lat[::-1]
 y0=float(lat[0]);x0=float(lon[0])
 assert np.allclose(np.diff(lat),2.5) and np.allclose(np.diff(lon),2.5)
 d=d.tolist();lp=np.log(lev).tolist()
 def sample(t,x,y,h):
  a=(x-x0)*.4;b=(y-y0)*.4;q=(loss0+t-18000)/21600
  i,j=int(a),int(b);a-=i;b-=j
  assert i>=0 and j>=0 and 0<=q<=1
  p00,p01,p10,p11=d[j][i],d[j][i+1],d[j+1][i],d[j+1][i+1]
  s=(1-a)*(1-b);u=a*(1-b);v=(1-a)*b;w=a*b
  def f(n,k):
   z,l=p00[n][k];p,r=p01[n][k];g,h=p10[n][k];y,m=p11[n][k]
   return (s*z+u*p+v*g+w*y)*(1-q)+q*(s*l+u*r+v*h+w*m)
  n=max(0,min(9,int(h/1400)+1))
  while n and f(n,3)>h:n-=1
  while f(n+1,3)<h:n+=1
  z=f(n,3);a=max(0,(h-z)/(f(n+1,3)-z))
  def blend(k):return (1-a)*f(n,k)+a*f(n+1,k)
  return m.exp(lp[n]*(1-a)+lp[n+1]*a),blend(0),blend(1),blend(2)
 return sample
def independent(s,i):
 air=atmosphere(s['w'])
 l,a,b=sc.settings()[int(i)]*D
 w=(b-a)/8.027
 tau=12;span=2*(a-l)/w;start=-s['sec']
 ice=CubicHermiteSpline([start,start+tau],[s['gamma'],l],[s['dg'],0.])
 assert start+tau<=-span
 def direction(t):
  if t<start+tau:return float(ice(t)),float(ice(t,1))
  if t<-span:return l,0.
  if t<0:return l+(t+span)**2*w/(2*span),w*(t+span)/span
  return a+t*w,w
 def weather(t,x,y,h):return air(t,x,y,h/(1+h/R))
 def ode(t,u,stat=False):
  h,x,y,V,d,energy=u
  g,r=direction(t)
  cg=m.cos(g);sg=m.sin(g);ex=m.cos(d);ey=m.sin(d)
  P,T,wx,wy=weather(t,x,y,h)
  east=V*cg*ex+wx;north=V*cg*ey+wy
  dh=-V*sg
  k=m.sqrt(1-e.e2*m.sin(y*D)**2)
  dx=east/(e.earth/k+h)/m.cos(y*D)/D
  dy=north/(e.earth*(1-e.e2)/k**3+h)/D
  eps=.002
  def wind(dt):return np.array(weather(t+dt,x+dt*dx,y+dt*dy,h+dt*dh)[2:])
  ax,ay=(wind(eps)-wind(-eps))/(2*eps)
  along=ax*ex+ay*ey
  n=cg+(along*sg-V*r)/G
  qs=.5*P*100/(287.05287*T)*V**2*427.8
  mass=s.get('mass',174369)
  cl=mass*G*n/qs
  cd=.034+.051*cl*cl
  if s.get('drag')=='alternative':cd=.024+.047*cl**2
  if s.get('drag')=='study8':
   from b777_fuel import drag_polar
   cd=drag_polar(cl,V/m.sqrt(1.4*287.05287*T))[0]
  drag=cd*qs/mass
  if stat:
   M=V/m.sqrt(1.4*287.05287*T)
   return M,met.kcas(M,P),n,cl,east,north,dh
  return [dh,dx,dy,G*sg-drag-along*cg,(ax*ey-ay*ex)/(V*cg),V*(drag+along*cg)/G]
 h,x,y=[s[k]for k in ('h','x','y')]
 P,T,wx,wy=weather(start,x,y,h)
 u=s['east']-wx;v=s['north']-wy
 state=[h,x,y,m.hypot(u,v,s['up']),m.atan2(v,u),0]
 times=[start,start+tau,-span,0.,8.027]
 checks=[];obs=[];energy=[]
 for t0,t1 in zip(times,times[1:]):
  ts=np.linspace(t0,t1,int(np.ceil((t1-t0)*5))+1)
  ivp=solve_ivp(ode,(t0,t1),state,t_eval=ts,method='DOP853',max_step=1.25,rtol=3e-10,atol=1.e-10)
  assert ivp.success
  state=ivp.y[:,-1]
  energy.extend(ivp.y[0]+ivp.y[-1]+ivp.y[3]**2/(2*G))
  stats=np.array([ode(t,z,True) for t,z in zip(ts,ivp.y.T)])
  if t0==start:np.testing.assert_allclose(stats[0,-3:],[s['east'],s['north'],s['up']],atol=1e-7)
  checks.extend(stats)
  if t1>=0:
   H,X,Y=state[:3]
   E,N,U=stats[-1,-3:]
   p={k:[v]for k,v in zip(('lon','lat','h','ve','vn','vz','ts'),(X,Y,H,E,N,U,T1+t1+68400))}
   bt,bf=fr.independent(p,0)
   obs.append((bt,bf,H,-U))
 M,C,N,L=np.array(checks).T[:4]
 (b0,f0,h0,sink0),(b1,f1,h1,sink1)=obs
 ok=max(M)<=.87 and max(C)<=330 and min(N)>=0 and max(N)<=2 and max(L)<=1.2 and h1>0
 return dict(id=s['id'],w=s['w'],sec=s['sec'],i=i,kin=int(ok),energy_m=np.ptp(energy),M=max(M),CAS=max(C),minload=min(N),maxload=max(N),CL=max(L),b0=b0,b1=b1,f0=f0,f1=f1,h0=h0,h1=h1,sink0=sink0,sink1=sink1)
if __name__=='__main__':print(independent(read('exhaust')[2],141))
