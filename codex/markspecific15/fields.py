from masks import *
def rotate(q,theta,sign=1):
 a=np.deg2rad(theta);x=sign*q[...,0];y=q[...,1]
 return np.stack([x*np.cos(a)+y*np.sin(a),y*np.cos(a)-x*np.sin(a),q[...,2]+0*a],-1)
def exact(x,y,q,v,ep,shift=0):
 out=[]
 for i in range(2):
  X,Y,H=q[:,i].T
  u,z,_=g.fwd(*np.broadcast_arrays(x,y,np.degrees(np.arctan2(X,Y)),np.hypot(X,Y)))
  b,f,c=terms(u,z,H+shift,i,ep)
  out.append([b,f+inner(c,v[:,i])])
 return np.array(out).transpose(1,2,0)
def freq(L,U,ordinary=False):
 lo,hi=(-13,13)if ordinary else (-28,18)
 a=[182,-2]-U-hi;b=[182,-2]-L-lo
 cold=np.maximum(a.max(-1),(-b).max(-1))
 warm=np.maximum(np.maximum(17,a[...,0]-6),a[...,1])-np.minimum(130,b.min(-1))
 return np.minimum(cold,warm)
def tests():
 rng=np.random.default_rng(9997);n=4096
 for ep in ['linear','hermite']:
  y=rng.uniform(-40,-25,(n,2));h=rng.uniform(0,12500,(n,2));B=np.array([18400,18387])+rng.uniform(-18,18,(n,2))
  x=np.stack([contours(y[:,i],h[:,i],i,ep,B[:,i])for i in range(2)],1)
  assert (abs(margins(B))<1).all()
  assert (abs(margins(B+100)).max((1,2))>1).all()
  angle=rng.uniform(0,360,n);w=rng.normal(0,130,(n,2,3));sign=rng.choice([-1,1],(n,1))
  v=rotate(w,angle[:,None],sign)
  assert np.abs(norm(w)-norm(v)).max()<1e-7
  for ordinary in (True,False):
   for warm in (True,False):
    e=rng.uniform(-13 if ordinary else -28,13 if ordinary else 18,(n,2))
    s=rng.uniform(17,130,(n,1))*warm;ds=rng.uniform(0,6,n)*warm
    f=[182,-2]-e-s;f[:,0]-=ds
    yy=np.zeros_like(f);bb=np.zeros_like(f)
    for i in range(2):
     X,Y,H=x[:,i],y[:,i],h[:,i];b,a,c=terms(X,Y,H,i,ep)
     v[:,i,2]=(f[:,i]-a-inner(v[:,i,:2],c[:,:2]))/c[:,2]
     # independent link via full velocity vectors and ECEF radial rates
     m=frame(X,Y);vel=(m*v[:,i,:,None]).sum(1);hor=(m[:,:2]*v[:,i,:2,None]).sum(1)
     S,V=state(-30.584+i*delay,ep)
     r=vec(X,Y,H)-S
     yy[:,i]=112-uplink*(inner(unit(r),vel-V)-inner(unit(vec(X,Y,0)-ideal),hor))-dn*inner(unit(S-ground),V)
     bb[:,i]=(norm(r)+norm(S-ground))*2e6/C-495679
    assert np.max(abs(f-yy))<1.e-6 and np.max(abs(bb-B))<1.e-6
    assert (freq(yy,yy,ordinary)<=1e-6).all() and (freq(yy[:,::-1],yy[:,::-1],ordinary)>0).all()
    bad=yy.copy();bad[:,1]=bad[rng.permutation(n),1]
    print(ep,ordinary,warm,'4096 positive and reversed negative, random-pair rejects',sum(freq(bad,bad,ordinary)>0))
if __name__=='__main__':tests()
