import numpy as np,sys
sys.path.insert(0,'../../markwind/src')
from wind import data,atm,ground,move,sound,tas,start,R,G,fine,endpoint
from audit import infer,bfo,dt,g
raw=dict(np.load('../../markproposal/src/samples.npz'))
def draw(seed,N,bias=False):
 rng=np.random.default_rng(int(seed))
 w=raw['weight']*(raw['seed']==seed)
 b=3/np.array([4.3]*5+[7])
 B=raw['std_resid'][:,6:]@b
 if bias:w=w*np.exp(np.minimum(600,.5*B**2/(1+b@b)))
 idx=np.searchsorted(np.cumsum(G.normal(w)),(np.arange(N)+rng.random(N))/N)
 a,o,p=[raw[k][idx]for k in ('arc7_lat','arc7_lon','params')]
 delta=3*(-B[idx]/(1+b@b)+rng.normal(size=N)/np.sqrt(1+b@b)) if bias else np.zeros(N)
 return a,o,p,rng.uniform(-90,90,N),rng.uniform(15,19,N),rng.uniform(17,130,N),rng.uniform(0,6,N),delta,rng.uniform(180,260,N)
def velocity(V,w,hd,U,W):
 assert np.all(V>abs(w))
 e,n=ground(np.sqrt(V*V-w*w),hd,U,W)
 return e,n
def force(e,n,w,U,W,T,P,t):
 # Ground-frame acceleration resolved into axes along and perpendicular to air velocity
 de,dn,dw=[np.gradient(q,t,axis=0,edge_order=2)for q in (e,n,w)]
 u=e-U;v=n-W
 H=np.hypot(u,v);V=np.hypot(H,w)
 drag=((g-dw)*w-de*u-dn*v)/V/g
 norm=((g-dw)*H+(de*u+dn*v)*w/H)/V/g
 side=(de*v-dn*u)/H/g
 load=np.hypot(norm,side)
 M=V/sound(T)
 K=340.294*np.sqrt(5*((P/1013.25*((1+.2*M*M)**3.5-1)+1)**(2/7)-1))*3600/1852
 Q=.7*M*M*P*100*427.8/(g*174369)
 return np.array([M.max(0),K.max(0),load.max(0),norm.min(0),(load/Q).max(0),drag.max(0),drag.min(0),(drag-(.015*Q+.04*load**2/Q)).min(0),(drag-(.034*Q+.051*load**2/Q)).min(0),np.abs(np.arctan2(side,norm)).max(0)*180/np.pi])
def glide(D,a,b,h,t,tr,ld,layers):
 # Move from the actual handover at layer boundaries. Trapezoidal update.
 dz=h/layers
 def v(t,a,b,H):
  f=H/30.48;u,v,T=D.query(t,f,a,b)
  V=tas(f,T)
  e,n=ground(V,tr,u,v)
  return e,n,V/ld
 for i in range(layers):
  H=h-i*dz
  e,n,w=v(t,a,b,H)
  a1,b1=move(a,b,e,n,dz/w)
  e1,n1,w1=v(t+dz/w/3600,a1,b1,H-dz)
  a,b=move(a,b,e/w+e1/w1,n/w+n1/w1,dz/2)
  t=t+dz*(1/w+1/w1)/7200
 return a,b
def fly(batch,Tend=45,warm=True,turn=True,prod='R2',steps=40,layers=16,shape=2,gain=0,slow=0):
 a,b,p,d,ld,offset,drop,delta,rec=batch
 D=data[prod];H=p[:,4]*30.48;tr=np.deg2rad(p[:,2]);turnrad=np.deg2rad(d)*turn
 U,W,T=D.query(start,p[:,4],a,b)
 V0=p[:,3]*sound(T)-slow
 V1=V0+gain
 shift=delta+warm*offset
 w0=np.zeros(len(a))
 for _ in range(6):
  e0,n0=velocity(V0,w0,tr,U,W)
  w0=infer(0,a,b,H,e0,n0,182,shift+warm*drop)
 e0,n0=velocity(V0,w0,tr,U,W)
 w1=w0+50;e1=e0;n1=n0
 for _ in range(6):
  h1=H-.5*dt*(w0+w1);a1,b1=move(a,b,(e0+e1)/2,(n0+n1)/2,dt)
  U1,W1,_=D.query(start+dt/3600,h1/30.48,a1,b1)
  e1,n1=velocity(V1,w1,tr,U1,W1)
  w1=infer(dt,a1,b1,h1,e1,n1,-2,shift)
 # Linearly decrease sink to the first glide speed, speed decreases as q^shape.
 L=Tend-dt;wf=10+0*a
 ar,br=move(a1,b1,e1,n1,L)
 q=np.linspace(0,1,steps+1)[:,None]
 tm=start+(dt+q*L)/3600
 hd=tr+turnrad*q*q*(3-2*q)
 for iteration in range(4):
  hf=h1-L*(w1+wf)/2
  Tf=D.query(start+Tend/3600,hf/30.48,ar,br)[2]
  Vf=tas(hf/30.48,Tf)
  wf=Vf/ld
  vf=np.hypot(Vf,wf)
  V=V1+(vf-V1)*q**shape
  w=w1+(wf-w1)*q
  h=h1-L*q*(w1+.5*(wf-w1)*q)
  def path(e,n,a,b,time):
   def accum(z):return np.vstack([np.zeros_like(a),np.cumsum((z[1:]+z[:-1])*(time/steps/2),axis=0)])
   return move(a,b,accum(e),accum(n),1)
  if iteration==0:ya,xb=a1+q*(ar-a1),b1+q*(br-b1)
  u,v,T2=(z.T for z in D.query(tm,h/30.48,ya,xb))
  e,n=velocity(V,w,hd,u,v)
  ya,xb=path(e,n,a1,b1,L)
  ar,br=ya[-1],xb[-1]
 # Reconstruct the initial segment to test frequency and force closure.
 wi=w0+(w1-w0)*q
 hi=H-dt*q*(w0+.5*(w1-w0)*q)
 ua,va,Ta=(z.T for z in D.query(start+dt*q/3600,hi/30.48,a+q*(a1-a),b+q*(b1-b)))
 ei,ni=velocity(V0+gain*q,wi,tr,ua,va)
 ai,bi=path(ei,ni,a,b,dt)
 f0=bfo(0,a,b,H,ei[0],ni[0],w0)+shift+warm*drop
 f1=bfo(dt,ai[-1],bi[-1],hi[-1],ei[-1],ni[-1],w1)+shift
 err=np.maximum(abs(f0-182),abs(f1+2))
 assert err.max()<.005 and max(abs(ei[-1]-e[0]))<.001
 # Ground position offset from trapezoid on first leg. Propagate to final endpoint.
 ar+=ai[-1]-a1;br+=bi[-1]-b1
 hf=h[-1]
 ug,vg,Tg=D.query(start+Tend/3600,hf/30.48,ar,br)
 vg0=tas(hf/30.48,Tg)
 eg,ng=ground(vg0,tr+turnrad,ug,vg)
 seam=np.hypot(np.hypot(eg-e[-1],ng-n[-1]),vg0/ld-w[-1])
 assert seam.max()<.01
 f=force(e,n,w,u,v,T2,atm.fl_to_hpa(h/30.48),q[:,0]*L)
 j=force(ei,ni,wi,ua,va,Ta,atm.fl_to_hpa(hi/30.48),q[:,0]*dt)
 extrema=np.maximum(f,j)
 for k in (3,6,7,8):extrema[k]=np.minimum(f[k],j[k])
 la,lo=glide(D,ar,br,hf,start+Tend/3600,tr+turnrad,ld,layers)
 return np.vstack([la,lo,hf/30.48,err,seam,w0,w1,*extrema])
def filters(res):
 la,lo,fl,err,seam,w0,w1,M,K,load,up,cl,drag,mind,margin,old,bank=res
 ok=(up>=0)&(w0>0)&(fl>0)&(cl<=1.2)&(margin>=0)
 basic=ok&(M<=.87)&(K<=330)&(load<=2.5)&(bank<65)
 loose=ok&(M<=.95)&(K<=380)&(load<=3)&(bank<75)
 return dict(any=np.ones(len(M),bool),pos=mind>0,polar=margin>=0,normal=basic&(drag<=.5),normal30=basic&(drag<=.30),normal40=basic&(drag<=.40),strict=basic&(old>=0)&(drag<=.4),relax=loose&(drag<=.5),relax40=loose&(drag<=.4),relax30=loose&(drag<=.3))
if __name__=='__main__':
 batch=draw(241381,2048)
 for T in [45,75]:
  for warm in (False,True):
   r=fly(batch,T,warm)
   print(T,warm,{k:v.sum()for k,v in filters(r).items()})
   print(np.percentile(r,[0,50,100],axis=1).T.round(6))
