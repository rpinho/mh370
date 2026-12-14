from core import *
def run():
 rng=np.random.default_rng(721);u=rng.uniform(20,200,4096);z=rng.uniform(90,500,4096)
 lim=u**2/(2*z)
 A=rng.uniform(.01,.99,len(u))*lim
 def cut(h,u,a):
  if u<=0 or u*u<=2*h*a:return np.inf
  return 2*h/(u+np.sqrt(u*u-2*h*a))
 t=np.array([cut(h,b,c)for h,b,c in zip(z,u,A)])
 assert np.max(abs(z-u*t+A*t*t/2))<1.e-6
 assert all(np.isinf(cut(h,b,c))for h,b,c in zip(z,u,lim*1.01))
 assert abs(z-u*t[rng.permutation(len(u))]+A*t[rng.permutation(4096)]**2/2).mean()>10
 print('4096 continuation roots, 4096 failed finite bounds as expected')
 out=[]
 for k,p in data():
  d=np.diff(p,axis=0)
  terminal=np.diff(d[-30:],axis=0)
  best=np.diff(d,axis=0)
  sensitivity=[]
  for w in (1,2,4,10):
   h=p[-1,2]
   velocity=(p[-1]-p[-1-w])/w
   sink=-velocity[2]
   speed=norm(velocity[:2])
   limit=(sink*sink/(2*h))if sink>0 else -1
   for a in (0,5,10,15,20,30):
    t=cut(h,sink,a)
    # no speed limit, allow full scalar horizontal acceleration equal to vertical cap independently
    dist=speed*t+.5*a*t*t if np.isfinite(t)else -1
    out.append(dict(case=k,w=w,height=h,speed=speed,sink=sink,stop=limit,empiricalU=best[:,2].max(),final30U=terminal[:,2].max(),empiricalH=norm(best[:,:2]).max(),final30H=norm(terminal[:,:2]).max(),acc=a,seconds=t if np.isfinite(t)else -1,bound=dist))
   sensitivity.append(limit)
  a=[q for q in out if q['case']==k and q['w']==1]
  print(k,'thresholds',np.round(sensitivity,2),'U30,max, H30,max',np.round([terminal[:,2].max(),best[:,2].max(),norm(terminal[:,:2]).max(),norm(best[:,:2]).max()],2),'1s bounds',np.round([q['bound']for q in a]))
 save('tail',out)
if __name__=='__main__':run()
