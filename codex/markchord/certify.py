"""Dual bounds on reachable displacement. SI units. Time normalized to [0,1]."""
import numpy as np

def dot(a,b):
 return np.einsum('...i,...i->...',a,b)
def norm(a):
 return np.sqrt(dot(a,a))
def unit(a):
 return a/np.maximum(norm(a),1e-12)[...,None]

def penalty(q,d,rad):
 # d is target mean velocity minus midpoint of mean wind uncertainty box.
 return dot(q,d)-dot(np.abs(q),rad)

def cone(q,d,rad,x,y,B,S):
 # B=A*T. Project onto q. Integrate two endpoint cones truncated by speed.
 n=norm(q)
 u=unit(q)
 a,b=dot(u,x), dot(u,y)
 meet=np.clip(.5+(b-a)/(2*B),0,1)
 i=np.clip((S-a)/B,0,meet)
 j=np.clip((S-b)/B,0,1-meet)
 H=(i*a+j*b+B/2*(i*i+j*j)+S*(1-i-j))
 grad=d-np.sign(q)*rad-x*i[:,None]-y*j[:,None]-u*(B/2*(i*i+j*j)+S*(1-i-j))[:,None]
 return penalty(q,d,rad)-n*H,grad,i,j

def multi(q,p,d,rad,x,y,B,S):
 # dual piecewise linear. Integrated acceleration support upper bounded by trapezoids.
 m=p.shape[1]-1
 h=q[:,None,:]+m*np.diff(p,axis=1)
 w=np.ones((1,m+1))
 w[:,[0,-1]]=.5
 H=dot(p[:,0],x)-dot(p[:,-1],y)+S*norm(h).mean(1)+B*(norm(p)*w).sum(1)/m
 s=S*unit(h)
 dq=d-np.sign(q)*rad-s.mean(1)
 dp=-(B/m)*unit(p)*w[...,None]
 dp[:,0]-=x
 dp[:,-1]+=y
 dp[:,:-1]+=s
 dp[:,1:]-=s
 return penalty(q,d,rad)-H,dq,dp

def optimize(d,rad,x,y,B,S,bearing,nstep=140,m=8):
 # q·bearing=1. Any q,p are certificates. No convergence assumption.
 q=bearing.copy()
 best=np.full(len(d),-np.inf)
 z=q.copy()
 mu=var=0.
 for j in range(48):
  val,g,i,k=cone(q,d,rad,x,y,B,S)
  z[val>best]=q[val>best]
  best=np.maximum(best,val)
  mu=.8*mu+.2*g
  var=.95*var+.05*g*g
  step=(.075*(1-j/48)**1.5)*mu/(np.sqrt(var)+1e-8)
  q+=step-dot(step,bearing)[:,None]*bearing
 q=z
 scalar=best.copy()
 _,_,i,k=cone(q,d,rad,x,y,B,S)
 t=np.linspace(0,1,m+1)
 p=(np.maximum(i[:,None]-t,0)-np.maximum(t-1+k[:,None],0))[...,None]*q[:,None,:]
 mu=var=0.
 for j in range(nstep):
  val,g,h=multi(q,p,d,rad,x,y,B,S)
  best=np.maximum(best,val)
  G=np.concatenate((g[:,None,:],h),axis=1)
  mu=.85*mu+.15*G
  var=.98*var+.02*G*G
  step=.009*(1-j/nstep)**1.5*mu/(np.sqrt(var)+1e-8)
  dq=step[:,0]
  q+=dq-dot(dq,bearing)[:,None]*bearing
  p+=step[:,1:]
 return scalar,best

def rms_min(d,rad,x,y):
 # Bessel bound on the normalized-time acceleration
 return np.sqrt(dot(x-y,x-y)+12*norm(np.maximum(abs(d-.5*(x+y))-rad,0))**2)
