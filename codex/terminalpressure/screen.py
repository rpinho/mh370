from pathlib import Path
from contextlib import chdir
import os,sys,numpy as np
from concurrent.futures import ProcessPoolExecutor
base=Path(os.environ['MH_ROOT']).resolve()
sys.path.insert(0,str(base/'pressurefuel'))
import runpf as p
from runpf import C as c,e,f,w
D,G,K=e.D,e.G,e.K
end=8.027
def settings():
 return np.array([(l,a,b)for l in np.arange(0,6.1,.5)for a in np.arange(4,12.1,.5)for b in np.arange(16,34.1,1)if a>l and 2*(a-l)*end/(b-a)<=40])
def refs():
 return [r for r in e.read(base/'pressureheight'/'results.csv')if r['mode']=='ray'and r['n']=='960'and r['lat']=='-37.75']
def initial(r,sec):
 t,*series=p.mainleg(r,4.)
 x,y,u,v=[np.interp(c.t1-sec,t,z)for z in series]
 h=c.metp(r['w'],np.array([c.t1-sec]),np.array([x]),np.array([y]),'ray')[3][0]
 return np.array([h,x,y,u,v])
def ctl(t,sec,angles):
 l,a,b=angles.T*D
 rate=(b-a)/end
 span=2*(a-l)/rate
 if t<12-sec:
  s=(sec+t)/12
  return l*s*s*(3-2*s),l*s*(1-s)*.5
 if t<0:
  s=np.maximum(0,1+t/span)
  return l+(a-l)*s*s,rate*s
 return a+rate*t,rate
def col(r):
 with chdir(base/'routeweather'):fn,lev=c.a.field(r['w'])
 A=fn([[c.t1,float(r['lat']),float(r['lon'])]])[0];z=A[:,3];lp=np.log(lev)
 h=c.R*z/(c.R-z)
 return h,lp,A
def air(h,col):
 z,lp,A=col
 i=np.clip(np.searchsorted(z,h)-1,0,len(z)-2)
 dz=z[i+1]-z[i];q=(h-z[i])/dz
 def blend(x):return x[i]+q*(x[i+1]-x[i])
 return np.exp(blend(lp)),blend(A[:,0]),blend(A[:,1]),blend(A[:,2]),(A[i+1,1]-A[i,1])/dz,(A[i+1,2]-A[i,2])/dz
def deriv(t,state,sec,angles,field):
 h,x,y,u,v=state
 P,T,wx,wy,sx,sy=air(h,field)
 gamma,dg=ctl(t,sec,angles)
 co=np.cos(gamma);si=np.sin(gamma)
 a=u-wx;b=v-wy
 V=np.hypot(a,b);a/=V;b/=V
 dh=-V*np.tan(gamma)
 V=V/co
 n=co+((a*sx+b*sy)*dh*si-V*dg)/G
 q=.5*P*100*V**2*427.8/(287.05287*T*174369*G)
 drag=.034*q+.051*n*n/q
 tang=G*(n*si-drag*co)
 N=e.earth/(1-e.e2*np.sin(y*D)**2)**.5;M=N**3*(1-e.e2)/e.earth**2
 d=np.array([dh,u/(N+h)/np.cos(y*D)/D,v/(M+h)/D,tang*a,tang*b])
 mach=V/np.sqrt(1.4*287.05287*T)
 stats=np.array([mach,c.a.kcas(mach,P),n,n/q,V,-dh])
 return d,stats
def obs(s,t,sink):
 h,x,y,u,v=s
 return e.timing(t+c.t1,x,y,h),e.frequency(t+c.t1,x,y,h,np.hypot(u,v)/K,np.arctan2(u,v)/D,-38,down=sink)
def scores(b0,b1,f0,f1):
 def score(ref,scale):
  weights=1/np.square(scale);dt=np.array([b0-ref[0],b1-ref[1]])
  return np.maximum(np.max(abs(dt)/np.array(scale)[:,None],axis=0),abs(weights@dt)/np.sqrt(weights.sum()))
 dst=score([18400,18380],[63.,43.]);alt=score([18422,18387],[94.,30.])
 freq=lambda offset:np.maximum(abs(f0+offset-182),abs(f1+offset+2))/13
 return dst,alt,freq(0),freq(-10),freq(10)
def run(q):
 np.seterr(invalid="raise",divide="raise",over="raise")
 r,sec,dt,angles=q
 if angles is None:angles=settings()
 s=np.broadcast_to(initial(r,sec)[:,None],(5,len(angles))).copy()
 field=col(r);high=np.full((6,len(angles)),-np.inf);low=-high
 def step(t,d,s):
  a,stats=deriv(t,s,sec,angles,field)
  np.maximum(high,stats,out=high);np.minimum(low,stats,out=low)
  bad=(high[0]>.87)|(high[1]>330)|(high[2]>2)|(high[3]>1.2)|(low[2]<0)|(s[0]<=0)
  if d<=0:return s,stats
  b,_=deriv(t+d*.5,s+d*.5*a,sec,angles,field)
  return np.where(bad[None,:],s,s+d*b),stats
 for t in np.arange(-sec,0,dt):s,_=step(t,dt,s)
 _,stats=step(0,0,s)
 sink0=stats[-1];b0,f0=obs(s,0,sink0);h0,x0,y0=s[:3];v0=stats[4]
 tgrid=np.linspace(0,end,int(16/dt)+1)
 for l,h in zip(tgrid,tgrid[1:]):s,_=step(l,h-l,s)
 _,stats=step(end,0,s)
 sink1=stats[-1];b1,f1=obs(s,end,sink1);h1=s[0]
 dst,alt,freq,minus,plus=scores(b0,b1,f0,f1)
 kin=(high[0]<=.87)&(high[1]<=330)&(high[2]<=2)&(high[3]<=1.2)&(low[2]>=0)&(h1>0)
 z=dict(flat=angles[:,0],a=angles[:,1],b=angles[:,2],h0=h0,h1=h1,x0=x0,y0=y0,kt0=v0/K,kt1=stats[4]/K,sink0=sink0,sink1=sink1,b0=b0,b1=b1,f0=f0,f1=f1,M=high[0],CAS=high[1],minload=low[2],maxload=high[2],CL=high[3],dst=dst,alt=alt,freq=freq,minus=minus,plus=plus,kin=kin.astype(int))
 assert all(np.isfinite(v).all()for v in z.values())
 return z
def controls():
 rng=np.random.default_rng(924);n=4096
 x,y,u,v,z,d=rng.uniform([88,-39,-80,-285,3000,5],[94,-35,5,-130,12000,100],(n,6)).T
 b,f0=obs((z,x,y,u,v),0,d)
 f1=obs((z,x,y,u,v),0,0)[1]
 sat=e.SAT(c.t1);normal=e.xyz(x,y,1.)-e.xyz(x,y,0.)
 loss=np.sum(e.unit(sat-e.xyz(x,y,z))*normal,axis=1)
 inv=(f1-f0)*e.C/1646652500/loss
 assert np.max(abs(inv-d))<1e-6 and np.min(abs(inv-np.roll(d,1)))>1e-6
 print('4096 injected sink rates',np.max(abs(inv-d)),'scrambled min',np.min(abs(inv-np.roll(d,1))),flush=True)
def args():return [(r,sec,1.,None) for r in refs() for sec in (120,240,360)]
if __name__=='__main__':
 controls()
 with ProcessPoolExecutor(4)as pool:A=list(pool.map(run,args()))
 rows=[];cases=[]
 for arg,z in zip(args(),A):
  r,sec,dt,_=arg;kin=z['kin']==1
  head=dict(w=r['w'],kind=r['kind'],sec=sec)
  both=kin&(z['dst']<=1)&(z['alt']<=1)
  accepted=both&(z['freq']<=1)
  stat=dict(**head,n=len(kin),kin=sum(kin),timing=sum(both),pass0=sum(accepted),minus=sum(both&(z['minus']<=1)),plus=sum(both&(z['plus']<=1)))
  print(stat,flush=True);rows.append(stat)
  for j in np.flatnonzero(accepted):cases.append(dict(**head,**{k:v[j]for k,v in z.items()}))
 e.write('counts',rows)
 if cases:e.write('cases',cases)
 for k in ['h0','h1','kt0','kt1','sink0','sink1','b0','b1','f0','f1','x0','y0']:
  if cases:print(k,min(r[k]for r in cases),max(r[k]for r in cases))
 np.savez_compressed('all.npz',**{k:np.array([z[k]for z in A])for k in A[0]})
