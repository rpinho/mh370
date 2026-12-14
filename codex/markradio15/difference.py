from radio import *
from tests import independent
def screen(x,y,ep,case):
 p=dict(data())[case]
 ref=float(read('clock')[case-1]['reference_s'])
 # Bounds for all test positions in nominal timing neighborhood. Two points of
 # a rigidly rotated local path must remain within 4 km of each other.
 S,V=state(-30.584,ep);s,v=state(-30.584+delay,ep)
 assert norm(V-v)<.03 and norm(S-s)<800 and norm(V)<85
 _,_,c=terms(x,y,0.,0,ep)
 d=35e6
 assert min(norm(S-ground),norm(s-ground),norm(ideal)-6.4e6,norm(S)-6.4e6,norm(s)-6.4e6)>d
 # subtractions of two unit directions, using derivative operator norm.
 # D(unit)=(I-uu')/r, hence difference <= 3*|r1-r2| / d^2.
 horiz=34000.; high=14000.; D=horiz*(1+high/R)+high
 dz=uplink*(D/d+horiz/R)
 eps=(norm(S-ideal)+high)/d
 dh=uplink*((3*horiz*eps+high*(1+horiz/R))/d+2.6*horiz/R*eps)
 sep=4000.
 bias=uplink*(.03+85*(sep+800)/d)+dn*(.03+85*800/d)
 ch=uplink*((sep+800+sep)/d+2.6*sep/R*eps)
 cz=uplink*((sep+800)/d+sep/R)
 out=[]
 for m in ('s1','s2','s4','cub','pch'):
  T,U,W,Q,H=interval(p,m)
  # Clip cells to exact clock range by re-evaluating the quadratic velocity hull.
  sel=(T[:,2]>=ref-60)&(T[:,0]<=ref+60)
  T=np.clip(T[sel],ref-60,ref+60);T[:,1]=T[:,[0,2]].mean(axis=1)
  if not len(T):continue
  U,W,Q,H=[f[sel]for f in (U,W,Q,H)]
  assert norm((Q-H)[...,:2]).max()*1.02+50<sep
  assert norm(Q-H).max()*1.02+50<sep
  assert max(norm(Q[...,:2]-p[-1,:2]).max(),norm(H[...,:2]-p[-1,:2]).max())*1.01+10120+40<horiz
  assert max(Q[...,2].max(),H[...,2].max())+5<high
  fun,vel,*_=curve(p,m)
  def ctrl(time):
   a,b,z=vel(time).transpose(1,0,2)
   return np.stack((a,2*b-(a+z)/2,z),axis=1)
  u,w=ctrl(T),ctrl(T+delay);delta=u-w
  width=float(m[1:])if m[0]=='s'else np.inf
  for pad in (0,1):
   rho=4*np.sqrt(2)/width*pad
   rz=.3048/width*pad
   yaw=np.deg2rad(.5)*pad
   dv=norm(delta[...,:2])+2*rho+yaw*(norm(u[...,:2])+norm(w[...,:2]))
   vert=c[2]*delta[...,2]+dz*abs(delta[...,2])+2*(c[2]+dz)*rz
   val=vert+(norm(c[:2])+dh)*dv+ch*(norm(w[...,:2])+rho)+cz*(abs(w[...,2])+rz)+bias
   j=np.unravel_index(val.argmax(),val.shape)[0]
   out.append(dict(id=case,method=m,pad=pad,bound=val.max(),lo=T[j,0],hi=T[j,2],excludes=val.max()<132))
 return out
if __name__=='__main__':
 out=[]
 for n,x,y in rows():
  if n in (671,674,1357):
   for ep in ('hermite','linear'):
    for case in (4,10):
     for a in screen(x,y,ep,case):out.append(dict(center=n,ep=ep,**a))
 save('differential',out)
 for m in ('s1','s2','s4','cub','pch'):
  print(m,[max(a['bound'] for a in out if a['pad']==j and a['method']==m)for j in (0,1)])
