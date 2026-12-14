from sensitive import *
def raw():
 knots=np.loadtxt('knots.csv',delimiter=',',skiprows=1)
 end=knots[np.abs(knots[:,0]-knots[:,2])<1e-7]
 assert len(end)==6
 return end
def menu(step):
 e=raw()
 a=np.tile(np.arange(0.,360.,step),6)
 j=np.repeat(np.arange(6),len(a)//6)
 q,v=vectors(p,'pch',np.full_like(a,303.5),a,np.ones_like(a))
 d=rotate(np.c_[e[j,3:5],a*0],a)
 return q-d[:,None,:],v,j,a
def calc(x,y,pack):
 q,v,*_=pack
 n=len(q);nsite=len(x)
 assert y.shape==x.shape
 z=np.tile(q,(nsite,1,1));w=np.tile(v,(nsite,1,1))
 X,Y=np.repeat(x,n),np.repeat(y,n)
 B,F=np.stack([exact(X,Y,z,w,ep)for ep in ('linear','hermite')],1)
 err=abs(margins(B)).max((0,2,3))
 E,S=least(F);E[err>1]=np.inf
 return [a.reshape(nsite,n)for a in (E,S,err)],B,F
def validate():
 control()
 rng=np.random.default_rng(52791);n=8192
 x=rng.uniform(92,96,n);y=rng.uniform(-36,-32,n)
 t=menu(.25)
 j=rng.integers(len(t[0]),size=n)
 q,v=[a[j]for a in t[:2]]
 for ep in ('linear','hermite'):
  B,F=exact(x,y,q,v,ep)
  for k in range(2):
   X,Y,_=g.fwd(x,y,np.degrees(np.arctan2(*q[:,k,:2].T)),norm(q[:,k,:2]))
   b,f=independent(X,Y,q[:,k,2],v[:,k],k,ep)
   assert max(abs(b-B[:,k]))<1e-6 and max(abs(f-F[:,k]))<1e-6
  # A deliberate swapped comparison should break the joint check
  print("shuffled over 100 Hz",sum(abs(F[:,0]-F[::-1,1])>100))
  assert (F[:,1]-F[:,0]<0).all()
  t0=terms(x,y,0.,0,'hermite')[0]
  Y=y+rng.uniform(-1,1,n);X=contours(Y,0,0,'hermite',t0)
  assert max(abs(terms(X,Y,0.,0,'hermite')[0]-t0))<1e-6
  print('direct and range',ep,n,flush=True)
def run():
 validate()
 records=[];stress=[];e=raw()
 for n,x,y in rows():
  for step in (.25,2):
   pack=menu(step);q,v,j,a=pack
   (E,S,err),B,F=calc(np.array([x]),np.array([y]),pack)
   u=E[0];best=u.argmin()
   records.append(dict(site=n,step=step,minimum=u.min(),t=e[j[best],0]if np.isfinite(u.min()) else '-',turn=e[j[best],1]if np.isfinite(u.min())else '-',angle=a[best]if np.isfinite(u.min())else '-',fits6=sum(u<=6),fits10=sum(u<=10),fits12=sum(u<=12),angles10=sum((u.reshape(6,-1)<=10).any(0)),timing=sum(err[0]<=1)))
   if n not in (75,671,1357):continue
   if step==.25:
    fixed=[f[best:best+1]for f in pack] if u[best]<=10 else None
    continue
   rng=np.random.default_rng(751301+n)
   m=4096
   for label in ('random','arc'):
    if label=='random':
     X,Y,_=g.fwd(np.full(m,x),np.full(m,y),rng.uniform(0,360,m),1000*np.sqrt(rng.uniform(4,225,m)))
    else:
     Y=y+rng.choice([-1,1],m)*rng.uniform(.02,1,m)
     X=contours(Y,0,0,'hermite',terms(x,y,0.,0,'hermite')[0])
    if fixed is not None:
     (fixedE,_,_),_,_=calc(X,Y,fixed)
     count=int((fixedE<=10).sum())
    else:count='-'
    h=[]
    for l in range(0,m,32):
     (U,_,_),_,_=calc(X[l:l+32],Y[l:l+32],pack)
     h.append(U.reshape(len(U),6,-1).min(2))
    H=np.vstack(h)
    for cap in (6,10,12):
     hit=H<=cap
     stress.append(dict(site=n,group=label,cap=cap,total=m,fixed10=count,any=sum(hit.any(1)),all=sum(hit.all(1)),**{'path'+str(i):sum(hit[:,i])for i in range(6)}))
    print(n,label,stress[-2],flush=True)
 save('centers',records);save('stress',stress)
if __name__=='__main__':run()
