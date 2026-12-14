from seed import *
sys.path.insert(0,str(base/'southmask'))
from survey import lab,load
names=['steep','recover','left','right','shallow']
def angle(t,aa,bb,mode):
 rate=(bb-aa)/end
 late=bb+.5*rate
 if t<1:return bb+rate*t*(1-t/2),rate*(1-t),0.
 if mode=='steep':return late,0*rate,0.
 dur=45 if mode=='shallow' else 30
 target=7 if mode=='shallow' else 5.6
 r=np.clip((t-1)/dur,0.,1.)
 d=target*D-late
 a=t-1-dur
 phi={'left':-25,'right':25}.get(mode,0)*D
 s=np.clip(min(a,84-a)/12,0.,1.)
 return late+d*r*r*(3-2*r),d*6*r*(1-r)/dur,phi*.5*(1-np.cos(s*np.pi))
def sample(H,field):
 i,A,lp,z=field
 j=np.maximum(0,(z<H[:,None]).sum(axis=1)-1)
 dh=z[i,j+1]-z[i,j];q=np.maximum(0.,(H-z[i,j])/dh)
 def blend(X):return X[i,j]+q*(X[i,j+1]-X[i,j])
 T,U,V=[blend(A[:,:,k])for k in range(3)]
 d=np.where(q>0,1/dh,0.)
 return np.exp(lp[j]+q*(lp[j+1]-lp[j])),T,U,V,(A[i,j+1,1]-A[i,j,1])*d,(A[i,j+1,2]-A[i,j,2])*d
def advance(t,state,m,aa,bb,field):
 h,x,y,u,v=state
 P,T,wx,wy,sx,sy=sample(h,field)
 g,dg,bank=angle(t,aa,bb,m);co=np.cos(g);si=np.sin(g)
 ax=u-wx;ay=v-wy;V=np.hypot(ax,ay);ax/=V;ay/=V;V/=co
 dh=-V*si
 norm=co+((ax*sx+ay*sy)*dh*si-V*dg)/G
 lift=norm/np.cos(bank)
 dyn=.5*P*100*V**2*427.8/(287.05287*T*174369*G)
 drag=.034*dyn+.051*lift*lift/dyn
 tang=G*(norm*si-drag*co);side=G*norm*np.tan(bank)
 N=e.earth/(1-e.e2*np.sin(y*D)**2)**.5;M=N**3*(1-e.e2)/e.earth**2
 deriv=np.array([dh,u/(N+h)/np.cos(y*D)/D,v/(M+h)/D,tang*ax+side*ay,tang*ay-side*ax])
 mach=V/np.sqrt(1.4*287.05287*T)
 return deriv,np.array([mach,c.a.kcas(mach,P),lift,lift/dyn,V,-dh])
def runmode(args):
 m,dt=args
 rows=e.read('starts.csv')
 h,x,y,u,v,aa,bb=np.array([[float(r[k]) for k in ['h','x','y','ve','vn','a','b']]for r in rows]).T
 state=np.array([h,x,y,u,v]);aa=aa*D;bb=bb*D
 n=len(rows);A=np.empty((n,11,4))
 for w in ['R1','R2']:
  use=np.array([r['w']==w for r in rows])
  with chdir(base/'routeweather'):fn,lev=c.a.field(w)
  A[use]=fn(np.column_stack([x[use]*0+c.t1+end,y[use],x[use]]))
 z=A[:,:,3];field=np.arange(n),A,np.log(lev),z/(1-z/c.R)
 bad=np.zeros(n,bool);stop=np.full(n,np.nan)
 hi=np.full((6,n),-np.inf);lo=-hi
 for t in np.arange(0.,1500.,dt):
  a,stats=advance(t,state,m,aa,bb,field)
  active=np.isnan(stop)
  hi[:,active]=np.maximum(hi[:,active],stats[:,active]);lo[:,active]=np.minimum(lo[:,active],stats[:,active])
  fail=active&((hi[0]>.87)|(hi[1]>330)|(hi[2]>2)|(hi[3]>1.2)|(lo[2]<0))
  bad[fail]=True;stop[fail]=t;active[fail]=False
  if not active.any():break
  b,_=advance(t+dt*.5,state+a*dt*.5,m,aa,bb,field)
  step=np.minimum(dt,-state[0]/b[0]);hit=active&(step<dt)
  state[:,active]+=step[active]*b[:,active]
  stop[hit]=t+step[hit]
 assert np.isfinite(stop).all()and np.isfinite(state).all()
 assert np.min(state[0])>-.0001 and np.max(abs(state[0,~bad]),initial=0.)<.0001
 out=[]
 for j,r in enumerate(rows):
  out.append(dict(i=j,w=r['w'],kind=r['kind'],sec=r['sec'],mode=m,step=dt,passed=int(not bad[j]),time=stop[j],height=state[0,j],lon=state[1,j],lat=state[2,j],M=hi[0,j],CAS=hi[1,j],CL=hi[3,j],n_min=lo[2,j],n_max=hi[2,j]))
 return out
if __name__=='__main__':
 lab();controls()
 with ProcessPoolExecutor(5)as pool:out=list(pool.map(runmode,[(m,dt)for m in names for dt in [.5,.25]]))
 rows=[]
 for a,b in zip(out[0::2],out[1::2]):
  print('mode',b[0]['mode'],sum(r['passed']for r in a),sum(r['passed']for r in b))
  for j,k in zip(a,b):
   assert k['i']==j['i']
   if j['passed'] and k['passed']:k['error_m']=c.g.inv(j['lon'],j['lat'],k['lon'],k['lat'])[2]
   else:k['error_m']=''
   k['coarse']=j['passed']
  rows.extend(b)
 e.write('flight',rows)
 print('max error',max((r['error_m']for r in rows if r['error_m']!=''),default=None))
