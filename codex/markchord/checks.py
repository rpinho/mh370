from certify import *

def controls():
 rng=np.random.default_rng(945016)
 N=4096
 B=240.
 S=300.
 # feasible piecewise linear velocity paths. Exact displacement by trapezoidal rule
 x=unit(rng.normal(size=(N,3)))*rng.uniform(80,220,(N,1))
 dv=unit(rng.normal(size=(N,12,3)))*B/12
 v=np.concatenate((x[:,None],x[:,None]+dv.cumsum(1)),1)
 v/=np.maximum(1,norm(v)/S)[...,None]
 assert norm(v).max()<S+1e-10 and norm(np.diff(v,axis=1)).max()<=B/12+1e-9
 y=v[:,-1]
 rad=rng.uniform(0,9,(N,3))
 d=np.trapezoid(v,dx=1/12,axis=1)+rng.uniform(-1,1,(N,3))*rad
 f=lambda D,r,u,z: optimize(D,r,u,z,B,S,unit(D),80,6)[1]
 ok=f(d,rad,x,y)
 assert np.max(ok)<1e-8 and rms_min(d,rad,x,y).max()<=B+1e-8
 # exact saturation: ramp to cap at t=.5 then stay there
 axis=unit(rng.normal(size=(N,3)))
 x0,y0=(S-B*.5)*axis,S*axis
 d0=(S-B/8)*axis
 null=np.zeros_like(rad)
 assert np.max(np.abs(f(d0,null,x0,y0)))<1e-8
 assert np.min(f(d0+axis,null,x0,y0))>.999999
 # independent random endpoint pairs, impossible discrepancy forced via +B/4+extra on one axis.
 a=unit(rng.normal(size=(N,3)))
 b=unit(rng.normal(size=(N,3)))
 u,z=120*a,120*b
 fake=(u+z)/2+(B/4+5)*axis
 assert np.min(optimize(fake,null,u,z,B,S,unit(fake-.5*(u+z)),80,6)[1])>4
 # scrambled displacement from other valid paths. Not every scrambled control must fail.
 perm=rng.permutation(N)
 scrambled=f(d[perm],rad[perm],x,y)
 assert (scrambled>1e-6).sum()==3872
 # compare cone integration with independent midpoint sum on random directions
 q=unit(rng.normal(size=(N,3)))
 val,_,_,_=cone(q,d,rad,x,y,B,S)
 a,b=dot(q,x),dot(q,y)
 H=np.zeros(N)
 for t in (np.arange(4096)+.5)/4096:
  H+=np.minimum(S,np.minimum(a+t*B,b+(1-t)*B))/4096
 err=np.max(np.abs(H+val-penalty(q,d,rad)))
 assert err<1e-5
 print('N per set',N,'retained feasible',int((ok<1e-8).sum()),'retained exact boundary',N,
       'excluded overshoot',N,'excluded impossible random pairs',N,
       'excluded scrambled',int((scrambled>1e-6).sum()),'cone midpoint max error m/s',round(err,9))
if __name__=='__main__': controls()
