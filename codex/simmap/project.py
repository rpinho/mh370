from fields import *
def project_bounds(pos,ep,base,orientation,sector,tail,shift=0,domain=0):
 # free change = change at reference sea-level in first BTO. Bound variation across domain-radius neighborhoods.
 k,m,T,V,Q=base; x,y=pos;S,d,eps=vars(ep)
 assert np.max(norm(Q[...,:2]))<21000 and domain<=135000
 width=np.array([int(w[1])if w[0]=='s'else np.inf for w in m])
 theta,sign=orientation
 ang=np.radians(sector)
 out=[]
 for i in (0,1):
  q=Q[:,i];v=V[:,i]
  b,f,c=terms(x,y,0.,i,ep)
  dirn=unit(S[i][0]-vec(x,y,0))
  grad=-inner(dirn,frame(x,y))
  # linearize timing in endpoint's ENU frame about local sea level.
  u=norm(q[...,:2]).max(1)
  dr=u*1.01+12;D=domain+tail
  drproj=(u*(ang+.01)+12+tail)*(norm(grad[:2])+D*(1/R+1/d))
  curv=dr**2/(2*R)+Z*dr/R+(dr+Z)**2/(2*d)
  transport=(2.6/R+1/d)*D*(u+Z)
  # A shift along the sea level changes first epoch exactly and second link up to satellite motion.
  motion=710*D/d*i
  db=(drproj+curv+transport+motion+3)*2e6/C
  # avoid double counting the tail's displacement across domain boundaries
  qr=rotate(q,theta,sign)
  B=b+(inner(qr,grad)+shift*grad[2])*2e6/C
  # Frequency at sea level, conservative guard on LOS and velocity
  a=dr+D
  vh=norm(v[...,:2]).max(-1);vz=abs(v[:,:,2]).max(-1)
  dh=(3*a*eps/d+(Z+Z*a/R)/d+a*2.6/R*eps)*uplink
  dz=uplink*((a*(1+Z/R)+Z)/d+a/R)
  slack=uplink*84*((a*(1+Z/R)+Z)/d)+dh*vh+dz*vz
  slack+=(norm(c[:2])+dh)*(4*np.sqrt(2)/width+vh*(ang+np.deg2rad(.5)))+(abs(c[2])+dz)*.3048/width
  F=f+inner(rotate(v,theta,sign),c)
  out.append([B.min(-1)-db,B.max(-1)+db,F.min(-1)-slack,F.max(-1)+slack])
 return np.stack([np.stack(q)for q in out],-1)
def timing(L,U,scale=1):
 # allowable additive BTO shift for fixed intervals
 sd=1/norm(1/sigma);w=(sd[:,None]/sigma)**2
 lower=np.maximum((cent-scale*sigma-U[...,None,:]).max(-1),inner(w,cent-U[...,None,:])-scale*sd)
 upper=np.minimum((cent+scale*sigma-L[...,None,:]).min(-1),inner(w,cent-L[...,None,:])+scale*sd)
 return np.stack([lower[...,0],lower[...,1],lower.max(-1)],-1),np.stack([upper[...,0],upper[...,1],upper.min(-1)],-1)
def orientations(step):
 theta=np.arange(0,360,step)
 return np.tile(theta,2)[:,None,None],np.repeat([1,-1],len(theta))[:,None,None]
def orientation_intervals(pos,ep,base,step,tail,shift=0,domain=0):
 L,U,P,Q=project_bounds(pos,ep,base,orientations(step),step/2,tail,shift,domain)
 return L,U,freq(P,Q),freq(P,Q,True)
def subset(base,ok):return [q[ok] for q in base]
def test():
 rng=np.random.default_rng(8834)
 n=4096
 for ep in ['hermite','linear']:
  base=cells(ep);k,m,T,V,Q=subset(base,rng.integers(0,len(base[0]),n))
  assert rotate(Q[:,0][:3],*orientations(10)).shape==(72,3,4,3)
  t=rng.uniform(0,1,(n,1,1))
  v=V[:,:,0]*(1-t)**2+2*V[:,:,1]*t*(1-t)+V[:,:,2]*t*t
  q=Q[:,:,0]*(1-t)**3+3*Q[:,:,1]*t*(1-t)**2+3*Q[:,:,2]*t*t*(1-t)+Q[:,:,3]*t**3
  a=rng.uniform(0,360,(n,1));s=rng.choice([-1,1],(n,1))
  for dom,y,r in [(0,-34.8,.25),(50000,-25,5),(120000,-39.8,5)]:
   x=contours(y,0,0,ep,18400.);pos=(x,y)
   L,U,F,G=project_bounds(pos,ep,[k,m,T,V,Q],(a,s),r,2000,0,dom)
   p,z,_=g.fwd(*np.broadcast_arrays(x,y,rng.uniform(0,360,n),rng.uniform(0,dom,n)))
   offset=terms(p,z,0,0,ep)[0]-18400
   X,Y,_=g.fwd(*np.broadcast_arrays(p,z,rng.uniform(0,360,n),rng.uniform(0,2000,n)))
   beta=a+rng.uniform(-r,r,a.shape)
   b,f=exact(X,Y,rotate(q,beta,s),rotate(v,beta+rng.uniform(-.5,.5,a.shape),s),ep)
   b=b-offset[:,None]
   err=np.maximum(L-b,b-U);h=np.maximum(F-f,f-G)
   assert max(err.ravel())<1e-6 and max(h.ravel())<1e-6
   print('4096 rotation and timing',ep,dom,'worst',err.max(),h.max(),'swapped rejects',((G<f[::-1])|(F>f[::-1])).any(-1).sum())
   lo,hi=timing(b,b)
   assert (((lo[:,:2]<=0)&(hi[:,:2]>=0))==(abs(margins(b)).max(-1)<=1)).all()
def sitesector():
 records=[]
 for ep in ['linear','hermite']:
  base=cells(ep)
  for name,grp,x,y in sites():
   if name not in ['N11838','N7166','N9342','A','B','N12062','patch','N11518']:continue
   for tail,pad,shift in [(2000,0,0),(2000,1000,0),(2000,0,-500),(2000,0,500),(5000,0,0)]:
    bm,ok=necessary((x,y),ep,tail,pad,shift)
    sub=subset(base,ok&(bm.min(-1)<=2))
    if len(sub[0])==0:continue
    L,U,h,o=orientation_intervals((x,y),ep,sub,3,tail+pad,shift)
    for scale in [1,2]:
     low,high=timing(L,U,scale)
     for i,cal in enumerate(['A','B','both']):
      score=np.maximum(low[...,i],-high[...,i])
      score=np.where(h<=0,score,999)
      j,b=np.unravel_index(np.argmin(score),score.shape)
      records.append(dict(ep=ep,name=name,tail=tail,pad=pad,shift=shift,scale=scale,cal=cal,n=(score<=0).sum(),margin=score.min(),k=sub[0][b],m=sub[1][b],t=sub[2][b,1]))
 save('sectors',records)
 for scale in [1,2]:
  for cal in ['A','B','both']:
   for tail,pad in [(2000,0),(2000,1000),(5000,0)]:
    z=[q for q in records if q['scale']==scale and q['cal']==cal and q['tail']==tail and q['pad']==pad and q['shift']==0]
    print(cal,scale,tail,pad,sorted(set(q['name']for q in z if q['n'])),min((q['margin'],q['name'])for q in z))
if __name__=='__main__':test();sitesector()
