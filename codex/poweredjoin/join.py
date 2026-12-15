from descent import *
sys.path.insert(0,str(root/'terminalpressure'))
import screen as sc
D=e.D
def starts():
 src=Path(os.environ['SINGLE'])
 rows=[r for r in e.read(src/'tests.csv') if r['nominal']=='1' and any(0<=float(r[k])<=250 for k in ['d0','d1'])]
 assert len(rows)==6
 out=[]
 for r in sc.refs():
  if r['w']!='R1':continue
  key='B-R1_'+r['kind']+'-60-10-1'
  q=[k for k in rows if k['id']==key]
  assert len(q)==3
  main=mainleg(r,2.)
  p,_,vals=track(r,main,60,10,1,1.,1)
  x,y,U,V,up,wx,wy=vals
  gamma=np.arctan2(-up,np.hypot(U-wx,V-wy))
  gr=grad(gamma,p[0])[-1]
  assert min(up)<-9 and 0<gamma[-1]<.1
  out.append(dict(id=key,h=p[1][-1],x=x[-1],y=y[-1],east=U[-1],north=V[-1],up=up[-1],gamma=gamma[-1],dg=gr))
 e.write('loss',out)
 return out
def begin(row):return np.array([row[k]for k in ['h','x','y','east','north']])
def control(t,row,tau,angles):
 if t<tau-120:
  l=angles[:,0]*D;start=row['gamma'];v=row['dg']
  x=(t+120)/tau
  return start+(l-start)*x*x*(3-2*x)+v*tau*x*(1-x)**2,(l-start)*6*x*(1-x)/tau+v*(1-x)*(1-3*x)
 return sc.ctl(t,120 if t>=-108 else 180,angles)
def local(t,x,y,h):
 return C.a.weather('R1',t+np.full_like(h,w.t1),x,y,h/(1+h/C.R))
def diff(t,state,tau,angles,row):
 h,x,y,u,v=state
 T,wx,wy,P=local(t,x,y,h)
 g,dg=control(t,row,tau,angles)
 co=np.cos(g);si=np.sin(g);ah=u-wx;bh=v-wy;V=np.hypot(ah,bh)
 ah/=V;bh/=V;V/=co
 dh=-V*si
 N=e.earth/(1-e.e2*np.sin(y*D)**2)**.5;M=N**3*(1-e.e2)/e.earth**2
 dx=u/(N+h)/np.cos(y*D)/D;dy=v/(M+h)/D
 eps=.02
 _,wx2,wy2,_=local(t+eps,x+dx*eps,y+dy*eps,h+dh*eps)
 shear=((wx2-wx)*ah+(wy2-wy)*bh)/eps
 n=co+(shear*si-V*dg)/G
 q=.5*P*100*V**2*427.8/(f.R*T*f.Z*G)
 drag=.034*q+.051*n*n/q
 tg=G*(n*si-drag*co)
 mach=V/np.sqrt(1.4*f.R*T)
 return np.array([dh,dx,dy,tg*ah,tg*bh]),np.array([mach,C.a.kcas(mach,P),n,n/q,V,-dh])
def batch(row,tau,dt):
 angles=sc.settings()
 s=np.broadcast_to(begin(row)[:,None],(5,len(angles))).copy()
 high=np.full((6,len(angles)),-np.inf);low=-high
 ok=np.ones(len(angles),bool)
 def step(t,d,s):
  a,stats=diff(t,s,tau,angles,row)
  if t==-120:assert max(abs(stats[5]+row['up']))<1e-8
  np.maximum(high,stats,out=high);np.minimum(low,stats,out=low)
  ok[:]&=(high[0]<=.87)&(high[1]<=330)&(high[2]<=2)&(high[3]<=1.2)&(low[2]>=0)&(s[0]>0)
  if d<=0:return s,stats
  b,_=diff(t+d*.5,s+d*.5*a,tau,angles,row)
  return np.where(ok[None,:],s+d*b,s),stats
 for t in np.arange(-120,0,dt):s,_=step(t,dt,s)
 _,stats=step(0,0,s)
 b0,f0=sc.obs(s,0,stats[5]);h0=s[0]
 grid=np.linspace(0,sc.end,int(16/dt)+1)
 for l,h in zip(grid,grid[1:]):s,_=step(l,h-l,s)
 _,stats=step(sc.end,0,s);b1,f1=sc.obs(s,sc.end,stats[5])
 dst,alt,freq,minus,plus=sc.scores(b0,b1,f0,f1)
 lim=np.maximum(dst,alt)
 hit=lambda margin,score:ok&(lim<=margin)&(score<=margin)
 info=dict(id=row['id'],tau=tau,dt=dt,n=len(ok),kin=sum(ok),timing=sum(ok&(lim<=1)),nominal=sum(hit(1,freq)),tight=sum(hit(.5,freq)),minus=sum(hit(1,minus)),plus=sum(hit(1,plus)))
 print(info,flush=True)
 ix=np.where(hit(1.,freq))[0]
 rec=[dict(id=row['id'],tau=tau,i=j,flat=angles[j,0],a=angles[j,1],b=angles[j,2],h0=h0[j],h1=s[0,j],lim=lim[j],freq=freq[j],ratio=max(lim[j],freq[j]))for j in ix]
 return info,rec
if __name__=='__main__':
 sc.controls()
 cases=[];stats=[]
 for row in starts():
  for tau in [12,6,24]:
   d,r=batch(row,tau,1.)
   stats.append(d);cases.extend(r)
   e.write('stats',stats)
   if cases:e.write('cases',cases)
