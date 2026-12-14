from pathlib import Path
import os,sys,numpy as np
sys.path.insert(0,os.environ['JOIN'])
from join import e,C,f,w,G,K,D,sc,diff,local
from contextlib import chdir
with chdir(Path(os.environ['MH_ROOT'])/'routeweather'):C.a.field('R1')
root=Path(os.environ['JOIN'])
rows=[r for r in e.read(root/'verified.csv')if r['tight']==r['passed']=='1'and r['tau']=='12']
assert len(rows)==39
initial={r['id']:r for r in e.read(root/'loss.csv')}
orig=lambda k:np.array([float(initial[r['id']][k])for r in rows])
obs=lambda k:np.array([float(r[k])for r in rows])
q0=np.array([orig(k) for k in ('h','x','y','east','north')])
s0={k:orig(k)for k in ('gamma','dg')}
angles=np.array([obs(k)for k in ('flat','a','b')]).T
end=sc.end
leads=[120,20,10,5,2,1,.5,.25,0]
def rk(t,z,dt,fn):
 k1=fn(t,z);k2=fn(t+dt/2,z+k1*dt/2);k3=fn(t+dt/2,z+k2*dt/2);k4=fn(t+dt,z+k3*dt)
 return z+dt/6*(k1+2*k2+2*k3+k4)
def command(dt):
 states={}
 z=q0.copy()
 vel=lambda t,z:diff(t,z,12,angles,s0)[0]
 for t in np.arange(-120,0+dt/2,dt):
  if -t in leads:
   v,r=diff(t,z,12,angles,s0)
   states[-t]=np.vstack([z,v[0],r[2],r[3]])
  if t<0:z=rk(t,z,dt,vel)
 assert max(abs(z[0]-obs('h0')))<.1
 assert max(abs(states[0][5]+obs('sink0')))<.005
 for t in np.linspace(0,end,33)[:-1]:z=rk(t,z,end/32,vel)
 assert max(abs(z[0]-obs('h1')))<.1
 print('commanded baseline maximum height error',max(abs(z[0]-obs('h1'))))
 return states
def ratios(T,P,V):return .5*P*100*V**2*427.8/(f.R*T*f.Z*G)
def propagate(states,dt):
 nrows=len(rows)
 methods=['const_cl','const_load','relax_3','relax_10']
 n=len(methods)*nrows
 Z=np.zeros((7,0));Z0=Z.copy()
 ref=np.zeros((4,0))
 high=np.zeros((4,0))
 def ode(t,z,stats=False):
  h,x,y,u,v,up,loss=z
  T,wx,wy,P=local(t,x,y,h)
  a=u-wx;b=v-wy;U=np.hypot(a,b);V=np.hypot(U,up);a/=U;b/=U
  co=U/V;si=-up/V
  q=ratios(T,P,V)
  age,n0,c0,method=ref
  cl=np.where(method==0,c0,np.where(method==1,n0/q,c0*(1+((1/n0)-1)*(1-np.exp(-(t+age)/np.where(method==2,3.,10.))))))
  lift=q*cl
  drag=.034*q+.051*lift**2/q
  tang=G*(lift*si-drag*co)
  N=e.earth/(1-e.e2*np.sin(y*D)**2)**.5;M=N**3*(1-e.e2)/e.earth**2
  du=tang*a;dv=tang*b
  dw=G*(lift*co+drag*si-1)
  work=drag*V-(du*wx+dv*wy)/G
  mach=V/np.sqrt(1.4*f.R*T)
  if stats:return np.array([mach,C.a.kcas(mach,P),lift,cl])
  return np.array([up,u/(N+h)/np.cos(y*D)/D,v/(M+h)/D,du,dv,dw,work])
 for t in np.arange(-120,dt/2,dt):
  if -t in leads:
   p=states[-t]
   znew=np.vstack([np.tile(p[:6],len(methods)),np.zeros(n)])
   Z=np.hstack([Z,znew]);Z0=np.hstack([Z0,znew])
   ref=np.hstack([ref,np.vstack([np.full(n,-t),np.tile(p[6:],len(methods)),np.repeat(np.arange(len(methods)),nrows)])])
   high=np.hstack([high,np.zeros((4,n))])
  high=np.maximum(high,ode(t,Z,True))
  if t<0:Z=rk(t,Z,dt,ode)
 first=Z.copy()
 grid=np.linspace(0,end,1+int(8/dt))
 for t in grid[:-1]:
  Z=rk(t,Z,grid[1],ode)
  high=np.maximum(high,ode(t+grid[1],Z,True))
 def energy(z):return z[0]+np.sum(z[3:6]**2,axis=0)/(2*G)+z[6]
 err=abs(energy(Z)-energy(Z0))
 print('energy',dt,max(err))
 assert max(err)<.001 and np.isfinite(high).all()
 kin=np.all(high<=np.array([.87,330,2,1.2])[:,None],axis=0)
 def sample(z,t):return sc.obs(z[:5],t,-z[5])
 b0,f0=sample(first,0);b1,f1=sample(Z,end)
 dst,alt,freq,minus,plus=sc.scores(b0,b1,f0,f1)
 score=np.maximum.reduce([dst,alt,freq])
 out=[]
 for i in range(len(kin)):
  r=rows[i%nrows]
  out.append(dict(id=r['id'],i=r['i'],lead=ref[0,i],method=methods[int(ref[3,i])],load=ref[1,i],CL=ref[2,i],release_h=Z0[0,i],release_east=Z0[3,i],release_north=Z0[4,i],release_up=Z0[5,i],h0=first[0,i],h1=Z[0,i],sink0=-first[5,i],sink1=-Z[5,i],b0=b0[i],b1=b1[i],f0=f0[i],f1=f1[i],score=score[i],kin=int(kin[i]),passed=int(kin[i] and score[i]<=1),tight=int(kin[i] and score[i]<=.5),m10=int(kin[i] and max(dst[i],alt[i],minus[i])<=1),p10=int(kin[i] and max(dst[i],alt[i],plus[i])<=1),energy=err[i]))
 return out
def controls():
 g=np.random.default_rng(5412);v=g.uniform(100,250,4096);gamma=g.uniform(-.4,.4,len(v))
 load=g.uniform(.1,1.5,len(v));drag=g.uniform(.01,.2,len(v))
 a=load*np.sin(gamma)-drag*np.cos(gamma)
 b=load*np.cos(gamma)+drag*np.sin(gamma)-1
 assert max(abs(a*np.cos(gamma)-(b+1)*np.sin(gamma)+drag))<1e-12
 assert max(abs(a*np.sin(gamma)+(b+1)*np.cos(gamma)-load))<1e-12
 assert min(abs(a*np.sin(gamma)+(b+1)*np.cos(gamma)-np.roll(load,1)))>1e-8
 print('4096 load and work inversions pass, zero shuffled matches')
controls()
states=command(.25)
out=propagate(states,.25)
states2=command(.125);fine=propagate(states2,.125)
assert len(fine)==len(out)==1404
for k in ('kin','passed','tight','m10','p10'):
 print('changes',k,sum(r[k]!=s[k] for r,s in zip(out,fine)))
for k in ['h1','sink1','score']:
 print(k,'max delta',max(abs(r[k]-s[k])for r,s in zip(out,fine)))
e.write('passive',out)
for l in leads:
 for m in ('const_cl','const_load','relax_3','relax_10'):
  q=[r for r in out if r['lead']==l and r['method']==m]
  print(l,m,len({tuple(round(r[k],4)for k in ('load','CL','release_h','release_east','release_north','release_up'))for r in q}),*[sum(r[k]for r in q)for k in ('kin','passed','tight','m10','p10')],min(r['sink1']for r in q),max(r['sink1']for r in q))
assert all(r[k]==s[k]for r,s in zip(out,fine)for k in ('passed','tight','kin','m10','p10'))
sys.path.insert(0,str(Path(os.environ['MH_ROOT'])/'finalheight'))
from path import atmosphere
from descent import track,mainleg
from scipy.integrate import solve_ivp
from math import hypot,sin,cos,sqrt
def check():
 atm=atmosphere('R1')
 for r in sc.refs():
  if r['w']!='R1':continue
  col=next(j for j,row in enumerate(rows) if r['kind']in row['id'])
  path,_,_=track(r,mainleg(r,2),60,10,1,1,1)
  n=np.sqrt(path[6][-1])
  print('normal load join',n,states[120][6,col])
  assert abs(n-states[120][6,col])<.001
 z=next(j for j,row in enumerate(rows) if row['i']=='2925' and 'tas' in row['id'])
 for l in [.25,0]:
  for model in ['const_load','const_cl']:
   ref=next(r for r in out if r['i']=='2925'and 'tas' in r['id']and r['lead']==l and r['method']==model)
   p=states[l][:,z]
   def fun(t,y):
    h,x,lat,u,v,up=y
    P,T,wx,wy=atm(t,x,lat,h/(1+h/C.R))
    a=u-wx;b=v-wy
    speed=hypot(a,b,up);q=ratios(T,P,speed)
    lift=p[6]if model=='const_load'else p[7]*q
    drag=.034*q+.051*lift*lift/q
    N=e.earth/sqrt(1-e.e2*sin(lat*D)**2);M=N**3*(1-e.e2)/e.earth**2
    U=hypot(a,b)
    acc=-G*(drag+lift*up/U)/speed
    return [up,u/(N+h)/cos(lat*D)/D,v/(M+h)/D,a*acc,b*acc,G*((lift*U-drag*up)/speed-1)]
   ret=solve_ivp(fun,[-l,end],p[:6],method='DOP853',atol=1e-10,rtol=1e-11,max_step=.1)
   assert ret.success
   y=ret.y[:,-1]
   assert abs(y[0]-ref['h1'])<.01 and abs(y[5]+ref['sink1'])<.001
   print('adaptive check',l,model,ref['load'],ref['sink1'],ref['f1'],ref['score'])
check()
