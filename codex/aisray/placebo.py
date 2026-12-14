from rays import *
def corr(A,C):
 a=A-A.mean(-1,keepdims=True);b=C-C.mean(-1,keepdims=True)
 return np.sum(a*b,axis=-1)/np.maximum(1e-10,np.linalg.norm(a,axis=-1)*np.linalg.norm(b,axis=-1))
def run():
 rng=np.random.default_rng(7836);r=np.sqrt(rng.uniform(4,529,4096))*1000;t=rng.uniform(0,2*np.pi,4096)
 x,y=M.transform(*(O[:,None]+[r*np.cos(t),r*np.sin(t)]))
 a,b=M.transform(*O)
 shifts=np.column_stack(((b-y)/150,(x-a)/150))
 ij=sample(U);obs=gap();values=[]
 for c in np.array_split(np.vstack([[0.,0.],shifts]),160):
  g=ij[:,None]+c.T[:,:,None,None]
  z=map_coordinates(Z,g,order=1,mode='constant',cval=np.nan)
  valid=np.isfinite(z).all(axis=(1,2))
  if not valid.any():continue
  h,_,intact=analyze(z[valid])
  inside=(V>=-obs[0,:,None])&(V<=obs[1,:,None])
  error=h-obs[:,None,:]
  centered=error-np.mean(error,axis=-1,keepdims=True)
  metrics=np.column_stack([np.mean(abs(error),axis=(0,2)), np.sqrt(np.mean(centered**2,axis=(0,2))),corr(h.sum(0),obs.sum(0)),np.sum(intact&inside,axis=(1,2))/inside.sum()])
  values.append(metrics)
 v=np.concatenate(values)
 for name,q in zip(['absolute mean','demeaned rms','width corr','intact shade'],v.T):
  print(name,round(q[0],5),'controls <= >=',sum(q[1:]<=q[0]),sum(q[1:]>=q[0]),len(q)-1,'p5 p50 p95',np.round(np.quantile(q[1:],[.05,.5,.95]),5))
 assert len(v)>3700
 np.savetxt('controls.csv',v,delimiter=',',fmt='%.9f',header='meanabsolute,demeanedrms,widthcorr,shade',comments='')
run()
