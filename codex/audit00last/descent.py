"""Reproduce the archived point-mass test, then replace the incoming state."""
import csv
import numpy as np
import met, screen as sc, radio as e, frozen as fr
from radio import D,K,G
from counts import read
from base import wr
T1=19169.416
R=6356766.
def startrow(q,p,name,sec=120):
 a=fr.corrected(p,name,.1);t=T1+68400-sec
 h,x,y,u,v,up=[np.interp(t,a['ts'],a[k]) for k in ('h','lon','lat','ve','vn','vz')]
 temp,wx,wy,P=met.weather(name,T1-sec,np.array([x]),np.array([y]),np.array([h/(1+h/R)]))[:,0]
 speed=np.hypot(u-wx,v-wy)
 gamma=np.arctan2(-up,speed)
 return dict(id=str(int(q['id'])),w=name,sec=sec,h=h,x=x,y=y,east=u,north=v,up=up,gamma=gamma,dg=0.,pressure=P,air_mach=np.hypot(speed,up)/np.sqrt(1.4*287.05287*temp))
def starts(seconds=(120,)):
 for kind,q,p in fr.cases():
  if kind!='direct':break
  for name in ('R1','R2'):
   for sec in seconds:yield startrow(q,p,name,sec)
def weather(name,t,x,y,h):
 # Use the bounding pair of vertical levels after horizontal interpolation.
 fn,lev=met.field(name)
 i=(x-85)*.4;j=(y+40)*.4;w=(T1+t-18000)/21600
 k=i.astype(int);l=j.astype(int)
 assert 0<=w<=1 and min(k.min(),l.min())>=0 and k.max()<6 and l.max()<22
 r=(i-k)[:,None];s=(j-l)[:,None]
 a=fn.values[1]*(1-w)+fn.values[2]*w
 def layer(ix,iy,iz=None):
  return a[iy,ix,:,3] if iz is None else a[iy,ix,iz,:3]
 def blend(z=None):
  return (1-s)*((1-r)*layer(k,l,z)+r*layer(k+1,l,z))+s*((1-r)*layer(k,l+1,z)+r*layer(k+1,l+1,z))
 hh=blend();height=h/(1+h/R)
 b=np.sum(hh<=height[:,None],axis=1)-1
 assert b.min()>=0 and b.max()<10
 m=np.arange(len(b));q=(height-hh[m,b])/(hh[m,b+1]-hh[m,b])
 P=np.exp(np.log(lev[b])*(1-q)+np.log(lev[b+1])*q)
 return (*((1-q[:,None])*blend(b)+q[:,None]*blend(b+1)).T,P)
def controls(t,s,angles,tau):
 if t<tau-s['sec']:
  u=(t+s['sec'])/tau;g=s['gamma'];delta=angles[:,0]*D-g;v=s['dg']
  return g+delta*u*u*(3-2*u)+v*tau*u*(1-u)**2,delta*6*u*(1-u)/tau+v*(1-u)*(1-3*u)
 return sc.ctl(t,1000,angles)
def rhs(t,state,s,angles,tau):
 h,x,y,u,v=state
 T,wx,wy,P=weather(s['w'],t,x,y,h)
 gamma,dg=controls(t,s,angles,tau)
 co,si=np.cos(gamma),np.sin(gamma);a=u-wx;b=v-wy
 V=np.hypot(a,b);a/=V;b/=V;V/=co
 dh=-V*si
 N=e.earth/np.sqrt(1-e.e2*np.sin(y*D)**2);M=N**3*(1-e.e2)/e.earth**2
 dx=u/(N+h)/np.cos(y*D)/D;dy=v/(M+h)/D
 eps=.02
 _,wx2,wy2,_=weather(s['w'],t+eps,x+dx*eps,y+dy*eps,h+dh*eps)
 shear=((wx2-wx)*a+(wy2-wy)*b)/eps
 n=co+(shear*si-V*dg)/G
 q=.5*P*100*V**2*427.8/(287.05287*T*s.get("mass",174369)*G)
 cd=.034*q+.051*n*n/q
 if s.get('drag')=='alternative':cd=.024*q+.047*n*n/q
 if s.get('drag')=='study8':
  cl=n/q;M=V/np.sqrt(1.4*287.05287*T)
  cd=q*(.0148+cl*cl/(np.pi*8.68*.85)+320*np.maximum(M-.805+.12*(cl-.45),0)**4)
 tang=G*(n*si-cd*co)
 mach=V/np.sqrt(1.4*287.05287*T)
 return np.array([dh,dx,dy,tang*a,tang*b]),np.array([mach,met.kcas(mach,P),n,n/q,V,-dh])
def signal(t,state,sink):
 h,x,y,u,v=state
 return e.timing(t+T1,x,y,h),e.frequency(t+T1,x,y,h,np.hypot(u,v)/K,np.arctan2(u,v)/D,-38,down=sink)
def batch(s,indices=None,dt=1.,tau=12):
 angles=sc.settings()
 if indices is None:indices=np.arange(len(angles))
 angles=angles[indices]
 a=np.array([s[k]for k in ['h','x','y','east','north']])
 state=np.repeat(a[:,None],len(angles),axis=1)
 high=np.full((6,len(angles)),-np.inf);low=-high
 ok=np.ones(len(angles),dtype=bool)
 def step(t,delta):
  nonlocal state
  change,obs=rhs(t,state,s,angles,tau)
  if t==-s['sec']:assert max(abs(obs[-1]+s['up']))<1e-7
  np.maximum(high,obs,out=high);np.minimum(low,obs,out=low)
  ok[:]&=(high[0]<=.87)&(high[1]<=330)&(high[2]<=2)&(high[3]<=1.2)&(low[2]>=0)&(state[0]>0)
  if delta:
   change2=rhs(t+delta/2,state+delta*change/2,s,angles,tau)[0]
   state[:,ok]+=delta*change2[:,ok]
  return obs[-1]
 n=int(np.ceil(s['sec']/dt))
 for t in np.linspace(-s['sec'],0,n+1)[:-1]:step(t,s['sec']/n)
 sink0=step(0,0);b0,f0=signal(0,state,sink0);h0=state[0].copy()
 sub=np.linspace(0,sc.end,int(16/dt)+1)
 for a,b in zip(sub,sub[1:]):step(a,b-a)
 sink1=step(sc.end,0);b1,f1=signal(sc.end,state,sink1)
 dst,alt,freq,*_=sc.scores(b0,b1,f0,f1)
 out=dict(i=np.array(indices),kin=ok.astype(int),dst=dst,alt=alt,lim=np.maximum(dst,alt),freq=freq,b0=b0,b1=b1,f0=f0,f1=f1,h0=h0,h1=state[0],sink0=sink0,sink1=sink1,M=high[0],CAS=high[1],minload=low[2],maxload=high[2],CL=high[3])
 for suffix,err in [('full',13),('half',6.5)]:
  warm,L,H=sc.fits(182-f0,-2-f1,-err,err)
  out.update({suffix:warm.astype(int),'low_'+suffix:L,'high_'+suffix:H})
 assert all(np.isfinite(v).all()for v in out.values())
 return out
def hits(z,lim=1):
 kin=z['kin']==1;tim=kin&(z['lim']<=lim)
 cold=tim&(z['freq']<=lim);warm=tim&(z['full' if lim==1 else 'half']==1)
 return kin,tim,cold,warm
def counts(s,z):
 k,t,c,w=hits(z);_,th,ch,wh=hits(z,.5)
 return dict(id=s['id'],w=s['w'],sec=s['sec'],n=len(k),kin=sum(k),timing=sum(t),zero=sum(c),warm=sum(w),both=sum(c&w),time_half=sum(th),zero_half=sum(ch),warm_half=sum(wh),both_half=sum(ch&wh))
def prior():
 return [r|dict(w='R1',sec=120)for r in read('loss')]
if __name__=='__main__':
 print(list(starts()))
 print(counts(prior()[0],batch(prior()[0])))
