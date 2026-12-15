import sys,os
from pathlib import Path
root=Path(os.environ['MH_ROOT']).resolve()
sys.path.insert(0,str(root/'terminalfootprint'))
from spatial import *
from scipy.spatial.transform import Rotation
def normal(h,p,r):
 # ENU, clockwise heading, positive pitch nose up, positive roll right wing down
 f=np.array([np.sin(h),np.cos(h),0]);right=np.array([np.cos(h),-np.sin(h),0])
 return np.cos(r)*(np.array([0.,0.,np.cos(p)])-np.sin(p)*f)+np.sin(r)*right
def controls():
 rng=np.random.default_rng(6021)
 vals=rng.uniform([-np.pi,-.6,-.6],[np.pi,.6,.6],(4096,3))
 v=np.array([normal(*q) for q in vals])
 test=Rotation.from_euler('ZXY',vals*[-1,1,1]).apply([0.,0.,1.])
 assert np.linalg.norm(v-test,axis=1).max()<1e-10
 assert (np.linalg.norm(v-test[rng.permutation(len(test))],axis=1)<1e-7).sum()<10
 el=rng.uniform(-np.pi/2,np.pi/2,4096);rad=6371+rng.uniform(.1,12,4096)
 closest=np.hypot(rad*np.cos(el),np.maximum(rad*np.sin(el),0))
 assert np.all((closest<6371)==(el < -np.arccos(6371/rad)))
 print('4096 attitude and Earth limb tests passed')
def track(arg):
 j,m=arg;r=starts[j];atm=atmosphere(r['w']);h,x,y,u,v,a,b=[float(r[k]) for k in ('h','x','y','ve','vn','a','b')]
 def met(t,x,y,h):return atm(t+end,x,y,h/(1+h/c.R))
 rate=(b-a)/end*D
 def control(t):
  if t<1:return b*D+rate*t*(1-t/2),rate*(1-t),0
  late=b*D+.5*rate
  if m=='steep':return late,0,0
  k=int(m[4:]) if m.startswith("fast") else 45 if m=='shallow'else 30
  diff=(7 if m=='shallow'else 5.6)*D-late
  a=max(0,min(1,(t-1)/k));u=max(0,min(1,(t-1-k)/12,(85+k-t)/12))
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
 tt=np.array([68.557,88.557,108.557])
 sol=solve_ivp(deriv,[0,tt[-1]],[h,x,y,u,v,0],rtol=5e-9,atol=1e-9,method='DOP853',max_step=4.,t_eval=tt)
 assert sol.success
 out=[]
 for t,(h,x,y,u,v,_) in zip(tt,sol.y.T):
  _,_,wx,wy=met(t,x,y,h);hd=math.atan2(u-wx,v-wy);g,_,phi=control(t)
  xyz=e.xyz(x,y,h);sat=e.SAT(19200.);delta=sat-xyz;rho=np.linalg.norm(delta);line=delta/rho
  east=np.array([-np.sin(x*D),np.cos(x*D),0]);up=np.array([np.cos(x*D)*np.cos(y*D),np.sin(x*D)*np.cos(y*D),np.sin(y*D)])
  vlocal=np.stack([east,np.cross(up,east),up])@line
  el=math.asin(vlocal[2]);stress=math.asin(1e5/rho)
  sphere=math.asin(np.dot(up,e.unit(sat-up*(6371000+h))))
  assert abs(el-sphere)<.002
  for alpha in [0,5,10]:
   n=normal(hd,alpha*D-g,phi);body=math.asin(vlocal@n)
   worst=el-math.acos(np.clip(n[2],-1,1))-stress
   assert body>=worst-1e-8
   out.append(dict(i=j,mode=m,seconds=t,alpha=alpha,height=h,lon=x,lat=y,elevation=el/D,clearance=body/D,worst=worst/D))
 return out
starts=e.read(root/'terminalfootprint/starts.csv')
if __name__=='__main__':
 controls()
 args=[(int(r['i']),r['mode'])for r in e.read(root/'terminalfootprint/mapped.csv')]
 assert len(set(args))==len(args)==313
 with ProcessPoolExecutor(4)as pool:rows=sum(pool.map(track,args,chunksize=8),[])
 e.write('clearance',rows)
 for t in [68.557,88.557,108.557]:
  for k in ('elevation','clearance','worst','height'):
   a=[r[k]for r in rows if r['seconds']==t];print(t,k,min(a),max(a))
