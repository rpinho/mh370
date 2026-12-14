import numpy as np
def fit(x,y):
 x0=x.mean(0);y0=y.mean(0)
 slope=((x-x0)*(y-y0)).sum(0)/((x-x0)**2).sum(0)
 return slope,y0-slope*x0
def controls():
 rng=np.random.default_rng(12221)
 x=rng.integers(340,390,size=(32,4096));m=rng.uniform(.025,.035,size=4096);b=rng.uniform(-11,-9,size=4096)
 y=x*m+b
 slope,intercept=fit(x[:24],y[:24])
 assert abs(slope-m).max()<1e-10 and abs(intercept-b).max()<1e-9
 rmse=lambda z:np.sqrt(np.mean((y[24:]-slope*z-intercept)**2,axis=0))
 assert np.max(rmse(x[24:]))<1e-10 and np.min(rmse(np.roll(x[24:],1,axis=1)))>.01
 print('4096 channels, 32768 exact predictions, all shifted channels rejected')
def raw():
 d=np.load('data.npz')
 assert np.all(d['ham']==(d['flags']&1)) and np.all(d['a'][d['idx']]==d['b'])and np.all(d['ae'][d['idx']]==d['be'])
 assert d['num'][54]==1503339 and np.all(d['q']==0)
 assert np.all(d['LGS']==-999)and np.all(d['MGS']==-999)
 x=d['HGS'][:,::-1].astype(float);y=d['rad'].astype(float)*1e9
 a=np.arange(202)
 for mirror in (0,1):
  g=(d['ham']==mirror)&(a!=54)&(d['quality']==0)
  for split in ('A','B','target'):
   if split=='target' and mirror==1:continue
   train=g if split=='target'else g&(a%4//2==int(split=='A'))
   test=a==54 if split=='target'else g&~train
   m,b=fit(x[train],y[train]);u=y[test];pred=x[test]*m+b
   err=abs(u-pred)
   print('mirror',mirror,split,'tr,te',train.sum(),test.sum(),'errors',err.size,'median,99%,max',np.percentile(err,[50,99,100]),'n over 1e-5',np.count_nonzero(err>1e-5))
   print('center ±5 columns max error',err[:,:,45:56].max())
   if split=='target':
    for j in (9,10):
     print('detector',j,'at 1309-1311, raw, observed, predicted, slope, implied DN0')
     for z in [x[54],u[0],pred[0],m,-b/m]:print(np.round(z[j,49:52],7))
     print('fixed center gain & intercept, predicted neighbors',np.round(m[j,50]*x[54,j,49:52]+b[j,50],6))
   assert err.max()<1e-5
   for name,z in [('wrongRows',x[test,::-1]),('shifted',np.roll(x[test],1,axis=2))]:
    print(name,'absolute errors >0.01 fraction',round(np.mean(abs(z*m+b-u)>.01),6))
    assert np.mean(abs(z*m+b-u)>.01)>.7
 if 'opp' in d:
  for flag,z in enumerate((x,d['opp'].astype(float))):
   for k in (0,1):
    idx=(a%4==2*k)&(a!=54)&(d['quality']==0)&(np.max(y,axis=(1,2))<5)&(np.min(y,axis=(1,2))>0)
    def arr(v):
     v=v[idx]-v[idx].mean(axis=-1,keepdims=True)
     return v.transpose(1,0,2).reshape(16,-1)
    cor=np.corrcoef(arr(y),arr(z))[:16,16:]
    print('orientation ±50','opposite' if flag else 'aligned',k,'diagonal mean',np.diag(cor).mean(),'row max mean',cor.max(axis=1).mean())
def summary():
 d=np.load('data.npz')
 for name,a in [('HGS',d['HGS'][:,::-1].astype(float)),('NASA',d['rad'].astype(float)*1e9)]:
  r=a[54]
  ring=np.max(abs(np.mgrid[-5:6,-5:6]),axis=0)>=3
  v=r[4:15,45:56][ring];bg=np.median(v);s=np.median(abs(v-bg))*1.4826
  print(name,'ring',bg,s)
  for k in (9,10):
   w=r[k,49:52]
   print('values',k,w,'minus pooled',w-bg,'flanks in pooled scales',((w-bg)/s)[::2].mean())
   for width in [5,10,15,25,50]:
    ref=r[k, np.isin(abs(np.arange(101)-50),np.arange(3,width+1))]
    print('side width',width,'bg',np.median(ref),'minus row median',w-np.median(ref),'mean flanks minus row',w[::2].mean()-np.median(ref))
if __name__=='__main__':controls();raw();summary()
