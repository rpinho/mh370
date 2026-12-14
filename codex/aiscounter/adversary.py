from referee import *
from scipy.special import erf
def assess(s,r):
 a=np.concatenate([independent(q)for q in s.transpose(1,0,2)],axis=2)
 raw=np.sort(np.min(a[:,0].reshape(-1,2,2),axis=2),axis=1)
 base=np.sort(r[0].reshape(2,2).min(axis=1))
 yes=np.all(raw>=base-1.e-7,axis=1)
 signs=(np.sign(a[:,1])==np.sign(r[1])).all(1)
 strict=(np.sign(a[:,2])==np.sign(r[2])).all(1)&(a[:,0].reshape((-1,2,2)).min(2)>=r[0].reshape(2,2).min(1)-1.e-7).all(1)&signs
 return yes,strict
def test():
 u,v,m=grid()
 d=dict(np.load('candidates.npz'))
 rng=np.random.default_rng(948)
 w=rng.choice(len(d['u']),4096,replace=False)
 ref=d['ref'];hit=qmatch(d['a'],ref)[0][:,0]
 a=d['u'][w];b=d['v'][w]
 q=np.zeros((len(a),2,301))
 for k,(aa,bb)in enumerate(zip(a,b)):
  for j,side in enumerate([-1,1]):
   s=m[len(v)//2+bb//5+side*np.arange(133,178),len(u)//2+aa//5-150:len(u)//2+aa//5+151]
   q[k,j]=s.mean(0)
 assert np.array_equal(assess(q,ref)[0],hit[w])
 clean=(distribution(q)<=2*np.array([[7.13333333,1.55555556],[14.26666667,2.]])).all((1,2))
 coef=ref[1].reshape(2,2)
 # Estimate step discontinuity matching strength after mean Gaussian smoothing
 k=np.arange(-750,751,5);s=np.array(k>=0,dtype=float)[None,:]
 calib=abs(response(s)[1][:,20:-20]).max()
 assert .78<calib<.84
 assert abs(independent(np.broadcast_to(s,(2,len(k))))[0,0].max())<.001
 print('ideal edge response',round(calib,4),'contrast matched',clean.sum())
 rows=[]
 for variant in ('reference','jitter','tilt','one'):
  add=np.zeros_like(q)
  for side in [0,1]:
   for boundary in [0,1]:
    target=(ref[3].reshape(2,2)[side,boundary]-4000)*5.
    move=np.zeros(len(q))
    if variant=='jitter':move=rng.uniform(-75,75,len(q))
    if variant=='tilt':move+=np.tan(np.radians(5))*775*(side*2-1)
    if variant=='one'and side==1:continue
    add[:,side]+=(k[None,:]>=target+move[:,None])*coef[side,boundary]/calib
  for amp in [.5,1,1.5,2,3]:
   yes,strict=assess(q+amp*add,ref)
   rows.append([variant,amp,int(yes.sum()),int(strict.sum()),int((yes&clean).sum()),int(clean.sum())])
   print(*rows[-1])
 save('planted',rows,'model relative hit strict matched ok')
 # Verify no new native zeroes across held-out test region, using a larger 1000 m exclusion at boundary.
 _,data,di,dj=load()
 main=0;other=0;scanned=0;bounds=[]
 l,t,dx,dy=load()[0]
 theta=np.radians([55.5563,145.5563]);A=np.stack((np.sin(theta),np.cos(theta)),1)
 for row in range(0,len(data),400):
  ii,jj=np.where(data[row:row+400]==0)
  if not len(ii):continue
  x=l+(jj+dj+.5)*dx;y=t-(row+ii+di+.5)*dy
  p=(np.stack(T.transform(x,y),axis=-1)-origin)@A.T
  ins=(abs(p[:,0])<20000)&(abs(p[:,1])<17000)
  masked=(abs(p[:,0])<500)&(abs(p[:,1])<700)
  main+=sum(masked&ins);other+=sum(~masked&ins)
  if (~masked&ins).any():bounds.append(p[~masked&ins])
 print('native blank in site, other',main,other)
 if bounds:print('other range',np.vstack(bounds).min(0),np.vstack(bounds).max(0))
if __name__=='__main__':test()
