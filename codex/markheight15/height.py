from test import *
def audit():
 validate()
 rng=np.random.default_rng(34013)
 for i in range(2):
  time=303.5+i*delay
  j=int(time);idx=np.arange(j-1,j+3)
  err=rng.uniform(-.49,.49,(8192,4));err[0]=np.array([1,-1,1,-1])*.49*(-1)**i
  z=p[idx,2]/.3048+err
  assert abs(np.round(z)-p[idx,2]/.3048).max()<1e-6
  w=PchipInterpolator(idx,z,axis=1)
  v=w(time,1)
  d=np.diff(z,axis=1)
  u=2*d[:,0]*d[:,1]/(d[:,0]+d[:,1]);a=2*d[:,1]*d[:,2]/(d[:,1]+d[:,2])
  assert np.max(d)<0
  r=time-j
  estimate=6*r*(1-r)*d[:,1]+(3*r*r-4*r+1)*u+(3*r*r-2*r)*a
  assert max(abs(estimate-v))<1e-8
  print('PCHIP',i,v[0],min(v),max(v))
def table():
 results=[];paths=raw()
 for ft in [0.,.49]:
  pp=p.copy()
  for i in range(2):
   pp[302+8*i:306+8*i,2]+=np.array([1,-1,1,-1])*ft*.3048*(-1)**i
  assert abs(np.round(pp[:,2]/.3048)-p[:,2]/.3048).max()<1e-5
  a=np.arange(3600)*.1;t=a*0+303.5
  for sign in (1,-1):
   q,v=vectors(pp,'pch',t,a,sign+0*a)
   for path in paths:
    d=rotate(np.tile([*path[3:5],0.],(len(a),1)),a,sign)
    z=q-d[:,None,:]
    for n,x,y in rows():
     B,F=np.stack([exact(x,y,z,v,ep)for ep in ('linear','hermite')],1)
     for orbit,ix in [('joint',[0,1]),('linear',[0]),('hermite',[1])]:
      timing=abs(margins(B[ix])).max((0,2,3))
      E,S=least(F[ix]);E[timing>1]=np.inf
      j=E.argmin()
      rec=dict(site=n,ft=ft,sign=sign,duration=path[0],turn=path[1],orbit=orbit,minimum=E[j],fits=int((E<=6).sum()),timing_count=sum(timing<=1),angle='-',startup='-',ratio='-',minerr='-',maxerr='-')
      if np.isfinite(E[j]):
       err=[]
       for u in ix:
        for k in range(2):
         X,Y,_=g.fwd(x,y,np.degrees(np.arctan2(*z[j,k,:2])),norm(z[j,k,:2]))
         b,f=independent(np.array([X]),np.array([Y]),z[j,k,2:3],v[j:j+1,k],k,('linear','hermite')[u])
         assert abs(b[0]-B[u,j,k])<1e-6 and abs(f[0]-F[u,j,k])<1e-6
         err.append([182,-2][k]-f[0]-S[j]-(1-k)*E[j])
       assert min(err)>=-28-1e-6 and max(err)<=18+1e-6
       rec.update(angle=a[j],startup=S[j],ratio=timing[j],minerr=min(err),maxerr=max(err))
      results.append(rec)
 save('height',results)
 for n,x,y in rows():
  print(n,[(o,round(min(h['minimum']for h in results if h['site']==n and h['ft'] and h['orbit']==o),4))for o in ['linear','hermite','joint']],flush=True)
if __name__=='__main__':audit();table()
