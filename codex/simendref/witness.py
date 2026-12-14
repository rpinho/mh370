from timing import *
def resolve(p,t,m,theta,ep,tail,az,hshift=0,sign=1):
 f,v,a,b=curve(p,m)
 t,theta,tail,az=np.broadcast_arrays(t,theta,tail,az)
 endx,endy,_=g.fwd(np.full_like(t,target[0]),np.full_like(t,target[1]),az,tail)
 ang=np.radians(theta)
 fields=[]
 for i in range(2):
  q=f(t+delay*i);w=v(t+delay*i)
  x,y=(q[...,:2]-p[-1,:2]).T
  faa=np.degrees(np.arctan2(sign*x,y))+theta
  u,z,_=g.fwd(endx,endy,faa,np.hypot(x,y))
  clk,a,b=terms(u,z,q[...,2]+hshift,i,ep)
  l,j=sign*w[:,0],w[:,1]
  rotated=np.stack([l*np.cos(ang)+j*np.sin(ang),j*np.cos(ang)-l*np.sin(ang),w[:,2]],-1)
  fields.append([clk,a+inner(b,rotated),u,z])
 return np.array(fields)
def margins(field,cal,noise='weak',s=1):
 b,f=field[:,:2].transpose((1,0,2))
 errlo,errhi=(-28,18)if noise=='weak'else (-13,13)
 r0,r1=np.array([182,-2])[:,None]-f
 lo=np.maximum(r0-errhi-6,r1-errhi)
 hi=np.minimum(r0-errlo,r1-errlo)
 warm=np.maximum(np.maximum(17-hi,lo-130),lo-hi)
 cold=np.max(np.stack([r0-errhi,r1-errhi,errlo-r0,errlo-r1]),axis=0)
 B=lines(s,cal)
 sig=np.max((B[:,2,None]-B[:,:2]@b),axis=0)
 BB=2*lines(0,cal)[:,2]-B[:,2]
 sig=np.maximum(sig,np.max(B[:,:2]@b-BB[:,None],axis=0))
 return sig,np.minimum(cold,warm),cold,warm,lo,hi
def test():
 rng=np.random.default_rng(712)
 b=np.ones((2,4,4096))
 b[:,0,:]=np.array([[18400],[18380]])
 for noise,(lo,hi)in [('weak',(-28,18)),('ordinary',(-13,13))]:
  err=rng.uniform(lo,hi,(2,4096))
  for warm in (False,True):
   shift=rng.uniform(17,130,len(err[0]))if warm else 0
   adjust=rng.uniform(0,6,len(err[0]))if warm else 0
   b[:,1,:]=np.array([[182],[-2]])-err-shift
   b[0,1,:]-=adjust
   assert np.max(margins(b,'both',noise)[1])<=1.e-8
   assert min(margins(b[::-1],'both',noise)[1])>0
   c=b.copy();c[1,0]-=80
   assert min(margins(c,'both',noise)[0])>0
   print('4096 exact both, reversed, timing controls',noise,warm)
def sample():
 test()
 examples=[]
 for k,p in data():
  if k not in (3,4,5,6,10):continue
  for m in ['s1','s2','s4','pch','cub']:
   T,v0,v1,q0,q1=interval(p,m)
   keep=gate(v0,v1,'hermite',55000,m,False)[1]
   if not keep.any():continue
   TT=T[keep]
   t=np.unique((TT[:,:1]+np.linspace(0,1,13)*(TT[:,2:]-TT[:,:1])).ravel())
   for h in [-500,0,500]:
    for scale in [1,2]:
     for sign in (1,-1):
      n=len(t);theta0=np.arange(0.,360.,4)
      phase=np.tile(t,len(theta0));theta=np.repeat(theta0,n)
      for dist in [0,5000,10000]:
       state=resolve(p,phase,m,theta,'hermite',dist+300.,145.,h,sign)
       for cal in ['A','both']:
        for noise in ['weak','ordinary']:
         sig,hz,cold,warm,lo,hi=margins(state,cal,noise,scale)
         ok=(sig<=0)&(hz<=0)
         if not np.any(ok):continue
         i=np.argmin(np.maximum(sig,hz))
         examples.append(dict(case=k,m=m,h=h,sign=sign,scale=scale,cal=cal,noise=noise,dist=dist,t=phase[i],theta=theta[i],b0=state[0,0,i],b1=state[1,0,i],f0=state[0,1,i],f1=state[1,1,i],clock=sig[i],freq=hz[i],cold=cold[i],warm=warm[i]))
  print('case',k,'examples',len(examples),flush=True)
 if examples:save('examples',examples)
 for h in [0,-500,500]:
  for scale in [1,2]:
   for cal in ['A','both']:
    for noise in ['weak','ordinary']:
     a=[r for r in examples if r['scale']==scale and r['cal']==cal and r['noise']==noise and r['h']==h]
     print(h,scale,cal,noise,*[sorted(set(r['case']for r in a if r['dist']==d))for d in [0,5000,10000]])
if __name__=='__main__':sample()
