from bound import *
def least(F):
 l=([164,-20]-F).max(0)
 h=([210,26]-F).min(0)
 common=np.minimum(130,h.min(1))
 extra=np.maximum(0,l[:,0]-common)
 yes=(common>=np.maximum(17,l[:,1])) & (common+extra<=h[:,0]+1e-9)
 return np.where(yes,extra,np.inf),common
def control():
 rng=np.random.default_rng(2311);n=8192
 start=rng.uniform(17,130,(n,1))
 add=rng.uniform(0,6,n)
 F=np.array([182,-2])-rng.uniform(-28,18,(2,n,2))-start
 F[:,:,0]-=add
 assert (least(F)[0]<=add+1e-7).all()
 assert (least(F[:,:,::-1])[0]>6).all()
 x=least(F[:,rng.permutation(n),:])[0]
 E=F.copy();E[:,:,0]=F[:,rng.permutation(n),0]
 print('planted, reversed, inconsistent offsets rejected',n,n,(least(E)[0]>6).sum())
 assert (x<=6).all() and (least(E)[0]>6).sum()>2000
def run():
 knots=np.loadtxt('knots.csv',delimiter=',',skiprows=1)
 a=np.arange(0,360,.25);t=np.full_like(a,303.5)
 out=[]
 for m in ('s1','pch'):
  q,v=vectors(p,m,t,a,np.ones_like(a))
  for duration,turn in np.unique(knots[:,:2],axis=0):
   r=knots[(knots[:,0]==duration)&(knots[:,1]==turn)][-1]
   assert abs(r[2]-duration)<1e-6 and abs(r[5])<1e-6
   d=rotate(np.tile([*r[3:5],0.],(len(a),1)),a)
   z=q-d[:,None,:]
   for n,x,y in rows():
    if n not in (671,674,1357):continue
    B,F=np.stack([exact(x,y,z,v,ep)for ep in ('linear','hermite')],1)
    err=abs(margins(B)).max((0,2,3))
    E,S=least(F)
    E[err>1]=np.inf
    j=E.argmin()
    record=dict(id=n,method=m,duration=duration,turn=turn,offset=E[j],passes6=int((E<=6).sum()),passes10=int((E<=10).sum()),passes12=int((E<=12).sum()),theta='-',startup='-',ratio='-')
    if np.isfinite(E[j]):
     record.update(theta=a[j],startup=S[j],ratio=err[j])
     for i,ep in enumerate(('linear','hermite')):
      for k in range(2):
       u=z[j,k]
       X,Y,_=g.fwd(x,y,np.degrees(np.arctan2(u[0],u[1])),norm(u[:2]))
       b,f=independent(np.array([X]),np.array([Y]),u[2:3],v[j:j+1,k],k,ep)
       assert abs(b[0]-B[i,j,k])<1e-6
       residual=[182,-2][k]-f[0]-S[j]-(1-k)*E[j]
       assert -28-1e-6<=residual<=18+1e-6
    out.append(record)
 save('sensitivity',out)
if __name__=='__main__':control();run()
