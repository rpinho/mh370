from score import g,loss
import numpy as np
d=np.genfromtxt('smos.csv',delimiter=',',names=True,dtype=None,encoding='utf8')
def span(v):
 x,y=v['x'],v['y'];i,j=np.triu_indices(len(x),1)
 if not len(i):return 0.
 return g.inv(x[i],y[i],x[j],y[j])[2].max()/1000
def groups(p,r):
 for k in np.unique(d['k']):
  v=d[(d[p]<r)&(d['k']==k)]
  if len(v)>=8 and span(v)>=100:yield v
def sample_loss(z,w):
 return np.array([[loss(d[c],d[k+str(w)]) for c in ['obs','cap'] for k in 'hb'] for d in z])
z=list(groups('FD',200));s=sample_loss(z,50)
for v,l in zip(z,s):
 print(v['k'][0],'n',len(v),'mean h, FDmin, med unc, RMS signal, H-B RMS, rain changes, centered fit',np.round([v['h'].mean(),v['FD'].min(),np.median(v['sig']),np.std(v['obs']),np.std(v['h50']-v['b50']),sum(v['obs']!=v['cap']),*np.sqrt(l)],4))
print('omitted',np.round(np.sqrt((s.sum(0)-s)/(len(z)-1)),4))
for p in ['FD','H','B']:
 for r in (200,150,100):
  q=list(groups(p,r))
  print(p,r,len(q),sum(map(len,q)),'RMS 50/0/75 H B Hrain Brain',np.round([np.sqrt(sample_loss(q,w).mean(0)) for w in [50,0,75]],5).ravel())
for noise in ('indep','corr','shuffle'):
 rng=np.random.default_rng(188)
 n=4096;res=[]
 for v in z:
  sig=v['sig']
  if noise=='shuffle':e=rng.permuted(np.tile(v['obs'],(n,1)),axis=1)
  else:
   e=rng.normal(size=(n,len(v)))
   if noise=='corr':
    i,j=np.indices((len(v),)*2)
    dist=g.inv(v['x'][i],v['y'][i],v['x'][j],v['y'][j])[2]/1000
    e=e@np.linalg.cholesky(np.exp(-dist/50)).T
   e*=sig
  h=v['h50'];b=v['b50'];D=h-b
  res.append([loss(e+D,0)-loss(e,0),loss(e-D,0)-loss(e,0),loss(e+D/2,0)-loss(e-D/2,0),loss(e,b)-loss(e,h),loss(e+D*10,0)-loss(e,0),loss(e-D*10,0)-loss(e,0)])
 m=np.mean(res,axis=0)
 print(noise,'H B midH baselineH 10xH 10xB',np.round((m>0).mean(1),4))
 assert .46<(m[2]>0).mean()<.54
for r in (150,100):
 z=list(groups('FD',r))
 print('secondary controls',r)
 for noise in ('indep','corr','shuffle'):
  rng=np.random.default_rng(188)
  n=4096;res=[]
  for v in z:
   sig=v['sig']
   if noise=='shuffle':e=rng.permuted(np.tile(v['obs'],(n,1)),axis=1)
   else:
    e=rng.normal(size=(n,len(v)))
    if noise=='corr':
     i,j=np.indices((len(v),)*2)
     dist=g.inv(v['x'][i],v['y'][i],v['x'][j],v['y'][j])[2]/1000
     e=e@np.linalg.cholesky(np.exp(-dist/50)).T
    e*=sig
   h=v['h50'];b=v['b50'];D=h-b
   res.append([loss(e+D,0)-loss(e,0),loss(e-D,0)-loss(e,0),loss(e+D/2,0)-loss(e-D/2,0),loss(e,b)-loss(e,h),loss(e+D*10,0)-loss(e,0),loss(e-D*10,0)-loss(e,0)])
  m=np.mean(res,axis=0)
  print(noise,'H B midH baselineH 10xH 10xB',np.round((m>0).mean(1),4))
  assert .46<(m[2]>0).mean()<.54
