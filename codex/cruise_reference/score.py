import csv,numpy as np
from scipy.stats import norm, chi2
from scipy.integrate import quad
from itertools import groupby
from statistics import stdev
rng=np.random.default_rng(70541)
def load(f):return list(csv.DictReader(open(f+'.csv')))
def stamp(x):
 h,m,s=x.split(':');return ((int(h)-19)%24)*3600+60*int(m)+float(s)
def metrics(x):
 return np.stack([np.ptp(x,axis=-1),np.max(abs(x),axis=-1),np.sum((x-x.mean(-1,keepdims=True))**2,axis=-1),abs(x[...,0]-x[...,-1])],axis=-1)
def controls():
 x=rng.normal(0,7,(4096,6));b=rng.normal(0,25,(4096,1));d=x+b
 assert np.allclose(metrics(x)[:,[0,2,3]],metrics(d)[:,[0,2,3]])
 assert np.allclose(metrics(x)[:,2],((x[:,:,None]-x[:,None,:])**2).sum((1,2))/12)
 assert np.allclose(metrics(x)[:,0],np.abs(x[:,:,None]-x[:,None,:]).max((1,2)))
 ix=rng.permutation(len(b));assert (abs((d-x)-b[ix]).max(1)<1e-8).sum()<10
 print('4096 cancellation checks, permuted matches',sum(ix==np.arange(len(b))))
controls()
obs=load('obs');early=obs[:8];rc=obs[8:12]+obs[-1:];calls=load('calls')[51:]
assert all(r['unit']=='4' and r['channel']=='IOR-R1200-0-36ED'for r in early+rc)
assert all(abs(stamp(r['utc'])-stamp('17:07:19'))<=60 for r in early)
assert all(r['code']=='0x15'for r in rc)
assert [int(r['observed'])for r in rc]==[111,141,168,204,252]
assert obs[12]['utc']==calls[-1]['utc']=='23:15:02.032' and obs[12]['observed']==calls[-1]['hz']=='219'
assert len(calls)==29 and all(r['channel']=='3737'for r in calls)
e=[int(r['observed'])for r in early];print('17:07',e,np.mean(e),stdev(e));assert e[4]==132
X={}
for k,g in groupby(load('residuals'),key=lambda r:r['case']):
 rows=list(g);assert len(rows)==34
 assert all(abs(stamp(r['utc'])-float(t['utc_s']))<1e-5 for r,t in zip(rc+calls,rows))
 z=np.array([float(t['freq_hz']) for t in rows])
 X[k,'R']=z[:5];X[k,'last']=np.r_[z[:5],z[-1]];X[k,'mean']=np.r_[z[:5],z[5:].mean()]
assert len(X)==12
with open('scores.csv','w')as f:
 w=csv.writer(f);w.writerow('case mode range max centeredSS firstLast minimax rms centeredRMS'.split())
 for (k,m),v in X.items():
  a=metrics(v);w.writerow([k,m,*np.round([*a,a[0]/2,np.sqrt(np.mean(v*v)),v.std()],6)])
def analytic(s,n,a):
 r,t,c,p=a
 return np.array([1-n*quad(lambda v:norm.pdf(v)*(norm.cdf(v+r/s)-norm.cdf(v))**(n-1),-9,9,epsabs=1e-9)[0],1-(2*norm.cdf(t/s)-1)**n,chi2.sf(c/s**2,n-1),2*norm.sf(p/s/2**.5)])
N=65536
with open('stress.csv','w')as f:
 w=csv.writer(f);w.writerow('case mode sigma model tailRange tailMax tailCenteredSS tailPair'.split());worst=0
 for m in ['last','R','mean']:
  t=np.array([stamp(r['utc'])for r in rc]+([]if m=='R'else [stamp(calls[-1]['utc'])if m=='last'else np.mean([stamp(r['utc'])for r in calls])]))
  n=len(t);z=rng.normal(size=(N,n));b=rng.normal(0,25,(N,1))
  corr=np.exp(-abs(t[:,None]-t)/3600)
  for s in [7,5.484,4.3177]:
   for method,data in [('ind',s*z),('bias',s*z+b),('hour',s*z@np.linalg.cholesky(corr).T)]:
    d=metrics(data)
    for (k,q),u in X.items():
     if m!=q:continue
     a=metrics(u);p=(d>=a).mean(0)
     if method=='ind':
      exact=analytic(s,n,a);worst=max(worst,max(abs(p-exact)))
      w.writerow([k,m,s,'analytic',*exact.round(6)])
     w.writerow([k,m,s,method,*p.round(6)])
 print('largest MC difference',worst);assert worst<.012
