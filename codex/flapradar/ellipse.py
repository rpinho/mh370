from score import *
models=[grid(k) for k in 'hb']
def solve(t0,x0,y0,E,m,W=0):
 t,y,x,f=m
 i=np.searchsorted(t,t0)
 ratio=(t0-t[i-1])/(t[i]-t[i-1])
 q=(abs(x-x0)<3.4);r=(abs(y-y0)<2.65)
 s=f[i-1][r][:,q]*(1-ratio)+f[i][r][:,q]*ratio
 X,Y=np.meshgrid(x[q],y[r])
 az,_,d=g.inv(np.full(X.shape,x0),np.full(Y.shape,y0),X,Y)
 v=np.stack((np.sin(np.radians(az)),np.cos(np.radians(az))))*d/1000
 if W>0:E=np.eye(2)*W/2
 u=np.linalg.inv(E)@v.reshape(2,-1)
 p=np.exp(-np.log(2)*np.sum(u*u,axis=0)).reshape(X.shape)*np.cos(np.deg2rad(Y))
 return np.sum(s*p)/np.sum(p)
def pair(u,v):
 az,_,d=g.inv(u['x'],u['y'],v[0],v[1])
 return np.array([np.sin(np.radians(az)),np.cos(np.radians(az))])*d/1000
out=a.copy()
dev=[]
for k in np.unique(a['k']):
 with h5py.File(next(raw.glob(k+'*.0'))) as f:
  ix=np.where(a['k']==k)[0]
  for j in ix:
   d=a[j];p=(d['i'],d['b'])
   e=np.array([pair(d,v) for v in zip(f['Navigation/cellonfoot'][p],f['Navigation/cellatfoot'][p])])
   E=(e[:2]-e[2:]).T/2
   assert 36<np.linalg.svd(E)[1].min()<np.linalg.svd(E)[1].max()<85
   for c,m in zip('hb',models):
    out[c+'120'][j]=solve(d['h'],d['x'],d['y'],E,m)
    dev.append(solve(d['h'],d['x'],d['y'],E,m,120)-a[c+'120'][j])
print('iso120 model quadrature discrepancy rms max',np.round([np.std(dev),max(abs(np.array(dev)))],5))
print('orientation FD200',np.sqrt(scores(groups('FD',200,3072),120).mean(0)).round(5))
a[:]=out
for p in ('FD','H','B'):
 z=groups(p,200,3072);s=scores(z,120)
 print(p,'ellipse',np.round(np.sqrt(s.mean(0)),5),'omit one',np.round(np.sqrt((s.sum(0)-s)/(len(s)-1)),5))
 z=groups(p,100,3072)
 print(p,'100km',len(z),np.sqrt(scores(z,120).mean(0)).round(5))
z=groups('FD',200,3072)
print('ellipse corr recoveries',np.round(ctrls(z,'corr',483),4))
rng=np.random.default_rng(950)
null=[]
for beams in z.values():
 sims=[]
 for d in beams:
  e=rng.normal(size=(4096,len(d)))@np.linalg.cholesky(np.exp(-np.abs(d['i'][:,None]-d['i'])*.1)).T*d['sig']
  mid=(d['h120']+d['b120'])/2+e
  sims.append(loss(mid,d['b120'])-loss(mid,d['h120']))
 null.append(np.mean(sims,axis=0))
dif=np.mean(null,axis=0);print('ellipse equal midpoint H rate',round(float(np.mean(dif>0)),4));assert .46<np.mean(dif>0)<.54
