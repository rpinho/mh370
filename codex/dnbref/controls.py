from models import *
def direct(A):
 r=A[:,ring]
 m=np.median(r,axis=1)
 s=np.maximum(1.4826*np.median(abs(r-m[:,None]),axis=1),1e-6)
 return (A[:,core]-m[:,None])/s[:,None]
def run():
 x=direct(A[same]);xt=direct(A[[T]])
 m,d=bank(.25)
 def score(x):
  e,jj,r=fit(x,m)
  e0=norm(x[:,np.arange(25)!=12])**2
  return e0-e**2,e**2,d[:,jj].T
 gain,loss,offset=score(xt)
 print('TARGET center-only RSS, point RSS, gain, offset',gain+loss,loss,gain,offset)
 delta=np.zeros(25);delta[12]=1
 def exact(p):
  injected=x.copy()
  # force the chosen height exactly, independent of background center value
  injected[:,12]=0
  injected+=p[None,:]/p[12]*xt[0,12]
  return injected
 def random():
  k=rg.integers(0,len(m),len(x))
  return x+m[k]*xt[0,12]/m[k,12,None],k
 sm=bank(.8)[0]
 out=[]
 def evaluate(label,arr):
  a,b,loc=score(arr)
  key=maxd[core]==1
  best=arr[:,key].max(axis=1)
  valid=(arr.argmax(axis=1)==12)&(arr[:,12]>=8)
  out.append(dict(kind=label,N=len(arr),detected=sum(valid),strongNeighbor=sum((best>=zn[T]-1e-8)&valid),strongGain=sum((a>=gain[0]-1e-8)&valid),goodFit=sum((b<=loss[0]+1e-8)&valid),both=sum((b<=loss[0]+1e-8)&(a>=gain[0]-1e-8)&valid),medianRSS=round(np.median(b),3),med_gain=round(np.median(a),3)))
  return valid,loc
 e=exact(delta)
 valid,_=evaluate('one pixel forced center',e)
 assert sum(valid)>11000
 evaluate('one pixel fixed amplitude',x+delta*xt[0,12])
 evaluate('shifted null',x)
 k=np.where(np.isclose(d[0],.35)&np.isclose(d[1],0))[0].item()
 target=exact(m[k])
 hit,loc=evaluate('target-like point',target)
 assert hit.mean()>.99
 print('within .2 row / absolute simulated offset',sum(hit&(abs(loc[:,0]-.35)<=.2)),len(hit))
 randoms,ks=random();vv,ll=evaluate('random point',randoms)
 print('random point within .20 pitch in both',sum((np.abs(ll-d[:,ks].T).max(axis=1)<=.2)&vv),'of',sum(vv))
 broad=sm[220];evaluate('broad gaussian',exact(broad))
 double=delta.copy();double[17]=ratio[T]
 evaluate('two adjacent impulses',exact(double))
 # Randomly shuffle all non-center samples of the two-pixel injection.
 shuffled=exact(double);other=np.arange(25)!=12
 shuffled[:,other]=rg.permuted(shuffled[:,other],axis=1)
 evaluate('permuted double',shuffled)
 # Draw a line through the spot as declared multi-pixel extended control.
 line=np.zeros(25);line[[2,7,12,17,22]]=[.3,.7,1,.7,.3]
 evaluate('five pixel line',exact(line))
 write('controls',out)
 # Absolute geometry checks via independent dot-product fit.
 for y in [xt,x[:4096]]:
  a,b,h=score(y)
  j=rg.integers(0,len(y),min(4096,len(y)))
  tests=y[j];u=h[j]
  index=np.rint((u[:,1]+.5)*20)*21+np.rint((u[:,0]+.5)*20)
  pm=m[index.astype(int)]
  independent=np.sum((tests-pm*np.maximum((pm*tests).sum(axis=1),0)[:,None])**2,axis=1)
  assert np.max(abs(independent-b[j]))<1e-7
 assert len(x)==11134 and np.isclose(gain[0],21.982,atol=1) and sum(off)==355
if __name__=='__main__':run()
