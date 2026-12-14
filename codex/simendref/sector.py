from join import *
from witness import resolve
def evaluate(k,p,m,ep,u,shift,sign,tail,noise,angle=2,synthetic=False):
 T,v0,v1,q0,q1,d0,d1=u
 w=int(m[1])if m.startswith('s')and noise else np.inf
 rho=4*np.sqrt(2)/w;z=.3048/w
 d,eps=variables(ep)
 modes=gate(v0,v1,ep,55000,m,noise)[1]
 H0=q0[...,2].min(1)+shift-1;H1=q1[...,2].min(1)+shift-1
 # discard all positions unable to hit A or B by primary certificate
 keep=modes&((residual([(H0,d0),(H1,d1)],ep,1,'A')<=tail)|(residual([(H0,d0),(H1,d1)],ep,1,'B')<=tail))
 if synthetic:keep=np.ones(len(T),bool)
 if not np.any(keep):return []
 t=T[keep,1];v0,v1,q0,q1,d0,d1=[j[keep]for j in [v0,v1,q0,q1,d0,d1]]
 assert max(d0.max(),d1.max())<16000
 seq=np.arange(0.,360.,angle)
 n=len(seq);theta=np.tile(seq,len(t));times=np.repeat(t,n);f,V,a,b=curve(p,m)
 raw=resolve(p,times,m,theta,ep,0.,0.,shift,sign)
 def bound(i,Q,U,D):
  h=f(t+delay*i);v=V(t+delay*i)
  deltaH=np.max(norm(U[...,:2]-v[:,None,:2]),axis=1)+rho+norm(v[:,:2])*np.radians(angle/2+.5)
  deltaZ=np.max(abs(U[...,2]-v[:,None,2]),axis=1)+z
  dh=np.max(abs(Q[...,2]-h[:,None,2]),axis=1)+1
  dr=np.max(norm(Q[...,:2]-h[:,None,:2]),axis=1)
  radius=tail+800+150+25+D*(.02+np.radians(angle/2))+dr
  _,b,c=terms(*target,h[:,2]+shift,i,ep)
  dv=(radius*(1+Z/R)+dh)/d
  err=(radius*3*eps/d+(dh+radius*Z/R)/d+2.6*radius/R*eps)*uplink
  zerr=(dv+radius/R)*uplink
  beta=raw[i,1].reshape(-1,n)
  # center coefficient bounds within D+radius of target
  kmax=norm(c[:,:2])+err+uplink*D*(3*eps/d+Z/R/d+2.6*eps/R)
  zmax=c[:,2]+zerr+uplink*D*(1/R+(1+Z/R)/d)
  var=uplink*84*dv+err*norm(v[:,:2])+zerr*abs(v[:,2])+deltaH*kmax+deltaZ*zmax
  r=raw[i,0].reshape(-1,n)+((np.sqrt(1-(bounds(ep,55000,i)[2]/uplink)**2)*(1+Z/R)*radius+dh)*2.e6/C)[:,None]
  return r,beta-var[:,None],beta+var[:,None]
 a,l,r=bound(0,q0,v0,d0);b,L,R1=bound(1,q1,v1,d1)
 if synthetic:return [(a,l,r),(b,L,R1)]
 cold=np.maximum.reduce([164-r,-20-R1,l-210,L-26])
 warm=np.maximum.reduce([28-r,-150-R1,l-193,L-9,132-r+L,l-R1-230])
 hz=np.minimum(cold,warm)
 out=[]
 for cal in ['A','both','B']:
  M=lines(1,cal)
  value=np.maximum.reduce([z-x*a-y*b for x,y,z in M])
  total=np.maximum(value,hz)
  i,j=np.unravel_index(total.argmin(),total.shape)
  out.append(dict(case=k,m=m,ep=ep,shift=shift,sign=sign,tail=tail,round=int(noise),cal=cal,margin=total[i,j],phase=t[i],angle=seq[j],freq=hz[i,j],timing=value[i,j],count=np.sum(total<=0),tested=total.size))
 return out
if __name__=='__main__':
 out=[]
 for k,p in data():
  if k not in (4,5,10):continue
  for m in ('s1','s2','s4','pch','cub'):
   for ep in ('hermite','linear'):
    r=screen(k,p,m,ep)
    if r is None or not len(r[0]):continue
    for offset in [0,-500,500]:
     for sign in [1,-1]:
      for error in ([False,True]if m.startswith('s')else [False]):
       for tail in [5000,10000]:
        out.extend(evaluate(k,p,m,ep,r,offset,sign,tail,error))
   print(k,m,len(out),flush=True)
 save('sectors',out)
 for cal in ['A','both']:
  for shift in [-500,0,500]:
   for tail in [5000,10000]:
    for rd in [0,1]:
     sel=[z for z in out if z['cal']==cal and z['shift']==shift and z['tail']==tail and z['round']==rd]
     print(cal,shift,tail,rd,[(k,round(min((z['margin']for z in sel if z['case']==k),default=999),3))for k in (4,5,10)])
