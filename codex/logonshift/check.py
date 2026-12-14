from doppler import *
from scipy.optimize import minimize_scalar,linprog
rng=np.random.default_rng(7308)
z=-res
assert z.shape==(71,7)
t=T-T[1];x=t[1:];y=z[:,1:]
print('times from ack',np.round(t,3))
print('required shifts Hz',np.round(z.min(0),2),np.round(z.max(0),2))
assert (z[:,0]+7<0).all()
def mono(p,w):
 high=np.minimum.accumulate(p+w,axis=-1)
 return (high>=np.maximum(0,p-w)).all(-1)
def mask(error):
 return np.max(abs(error),axis=-1)<=7
print('monotone with first',sum(mono(z,7)),'excluding first',sum(mono(y,7)))
def bounds(y,x,w):
 # y_ij=exp(alpha-beta*x_j); beta>=0; bound alpha from each measurement.
 y=np.atleast_2d(y)
 low=np.log(np.maximum(1e-100,y-w));high=np.log(np.maximum(1e-100,y+w))
 m=low[:,:,None]-high[:,None,:]
 dx=x[None,:]-x[:,None]
 q=m/np.where(dx,dx,1)
 minimum=np.maximum(0,np.where(dx>0,q,-np.inf).max((1,2)))
 maximum=np.where(dx<0,q,np.inf).min((1,2))
 return ((minimum<=maximum)&(y+w>0).all(-1)),minimum,maximum
def lp(p,x,w):
 H=np.stack([np.ones_like(x),-x],axis=1)
 return linprog([0,0],A_ub=np.vstack([H,-H]),b_ub=np.r_[np.log(p+w),-np.log(np.maximum(1e-100,p-w))],bounds=[(None,None),(0,None)]).success
ok,m,M=bounds(y,x,7)
assert np.array_equal(ok,[lp(p,x,7) for p in y])
print('any exponential within ±7',ok.sum())
print('any exponential within 3/5/7/10/14 Hz',[int(bounds(y,x,k)[0].sum()) for k in (3,5,7,10,14)])
# Exact acknowledgement, independent decay fit on three 18:27 samples.
b=np.array([minimize_scalar(lambda b:np.sum((v[0]*np.exp(-b*x[1:4])-v[1:4])**2),bounds=(.001,.1),method='bounded',options={'xatol':1e-13}).x for v in y])
tau=1/b
pred=y[:,:1]*np.exp(-b[:,None]*x)
err=pred-y
print('tau fitted s',np.round([tau.min(),tau.max()],3))
print('fit, conditional check, both',sum(mask(err[:,:4])),sum(mask(err[:,4:])),sum(mask(err)))
print('18:28 error range',np.round(err[:,4:].min(0),3),np.round(err[:,4:].max(0),3))
print('first extrapolation',np.round([min(y[:,0]*np.exp(-b*t[0])-y[:,0]),max(y[:,0]*np.exp(-b*t[0])-y[:,0])],3))
# Ground history normalized to ACK in Holland fig. 8
xy=np.array([[184,159],[248,231],[270,253],[788,436],[844,439]])
hist=(xy[:,0]-184)*240/930
def compare(A,base=61,report=False):
 shift=base-(xy[:,1]-159)*140/642
 raw=np.interp(x,hist,shift)
 shape=raw/base
 rate=-np.log(shift[2]/base)/hist[2]
 test=A[:,None]*np.exp(-x*rate)
 if report:
  print('ground times and shifts',np.round(hist,2),np.round(shift,2))
  print('ground linear interpolation and exponential',np.round(raw,3),np.round(test[0],3))
  print('ground exponential tau',round(float(1/rate),3))
  print('ground shape test at ±7 raw,scaled,exp',sum(mask(raw-y)),sum(mask(A[:,None]*shape-y)),sum(mask(test-y)))
 return A[:,None]*shape,test
scaled,template=compare(y[:,0],report=True)
for base in [59,60,61,62,63]:
 s,p=compare(y[:,0],base)
 print('terminal decline',base,'linear,exp,templates vs 18:27 only',sum(mask(s-y)),sum(mask(p-y)),sum(mask(s[:,1:4]-y[:,1:4])),sum(mask(p[:,1:4]-y[:,1:4])))
print('same-aircraft early normalized profile mismatch Hz')
hshift=61-(xy[:,1]-159)*140/642
dev=np.exp(-b[:,None]*hist)-hshift/61
print(np.round(dev.min(0)*61,2),np.round(dev.max(0)*61,2))
print('model, total, fitted pass, any exponential, historical scaled linear, historical scaled exp')
for group in ['proxy','B','D','V']:
 idx=np.array([r['k']==group for r in rs])
 print(group,idx.sum(),sum(idx&mask(err)),sum(idx&ok),sum(idx&mask(scaled-y)),sum(idx&mask(template-y)))
n=4096;A=rng.uniform(95,130,n);q=rng.uniform(.012,.026,n)
clean=A[:,None]*np.exp(-q[:,None]*x)
mock=clean+rng.uniform(-6.99,6.99,clean.shape)
shifted=np.roll(mock,1,axis=1)
assert bounds(mock,x,7)[0].all() and not bounds(shifted,x,7)[0].any()
assert mono(mock,7).all() and not mono(shifted,7).any()
scrambled=np.take_along_axis(mock,rng.normal(size=clean.shape).argsort(1),axis=1)
print('4096 injection and cyclic controls pass, random permutations accepted',sum(bounds(scrambled,x,7)[0]))
