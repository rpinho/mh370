import numpy as np
from radio import D
end=8.027
def settings():
 return np.array([(l,a,b)for l in np.arange(0,6.1,.5)for a in np.arange(4,12.1,.5)for b in np.arange(16,34.1,1)if a>l and 2*(a-l)*end/(b-a)<=40])
def ctl(t,sec,angles):
 l,a,b=angles.T*D
 rate=(b-a)/end
 span=2*(a-l)/rate
 if t<12-sec:
  s=(sec+t)/12
  return l*s*s*(3-2*s),l*s*(1-s)*.5
 if t<0:
  s=np.maximum(0,1+t/span)
  return l+(a-l)*s*s,rate*s
 return a+rate*t,rate
def scores(b0,b1,f0,f1):
 def score(ref,scale):
  weights=1/np.square(scale);dt=np.array([b0-ref[0],b1-ref[1]])
  return np.maximum(np.max(abs(dt)/np.array(scale)[:,None],axis=0),abs(weights@dt)/np.sqrt(weights.sum()))
 dst=score([18400,18380],[63.,43.]);alt=score([18422,18387],[94.,30.])
 freq=lambda offset:np.maximum(abs(f0+offset-182),abs(f1+offset+2))/13
 return dst,alt,freq(0),freq(-10),freq(10)
def fits(r,s,nlo,nhi,lo=17,hi=130):
 # r = measured frequency minus steady predicted at request, s = same at ack.
 # 0 <= request shift minus ack shift <= 6
 lower=np.maximum.reduce([s-nhi,r-nhi-6,np.full_like(r,lo)])
 upper=np.minimum.reduce([s-nlo,r-nlo,np.full_like(r,hi)])
 return lower<=upper,lower,upper
