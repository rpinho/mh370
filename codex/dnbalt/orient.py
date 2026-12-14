from align import *
a=h5py.File('../raw/SNPP_VIIRS.20140307T185400.L1A.nc')
d=np.load('data.npz');raw=a['earth_view_data/EV_DNB_HGS'][:202];rad=d['rad'].astype(float)*1e9;valid=d['q']==0
print('quality',np.unique(d['q'],return_counts=True))
for g in range(2):
 ok=(d['quality']==0)&(d['ham']==0)&(np.arange(202)!=54)&(np.arange(202)%4==2*g)&(np.max(rad,axis=(1,2))<5)&(np.min(rad,axis=(1,2))>0)
 y=rad[ok,:,35:66];y=y-y.mean(axis=-1,keepdims=True)
 print('cohort',g,ok.sum())
 assert ok.sum()>10
 for rev in [False,True]:
  x=raw[ok,:,::-1 if rev else 1].astype(float)
  stats=[]
  for lag in range(-32,33):
   p=x[:,:,1295+lag:1326+lag];p=p-p.mean(axis=-1,keepdims=True)
   f=lambda z:z.transpose(1,0,2).reshape(16,-1)
   m=np.corrcoef(f(y),f(p))[:16,16:]
   stats.append((m.max(axis=1).mean(),lag,m.argmax(axis=1)))
  for k in sorted(stats,key=lambda v:-v[0])[:3]:print(rev,k)
