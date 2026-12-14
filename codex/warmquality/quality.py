import csv,itertools,hashlib
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter,label
from pyproj import Geod
def loc(name,fn,sha):
 p=Path('..')/name/fn
 if not p.exists():p=Path('../..')/name/'src'/fn
 assert hashlib.sha256(p.read_bytes()).hexdigest()==sha
 return p

def measure(im):
 # Maximum same-sign edge across row/column pairs and adjacent fluctuations
 di=np.diff(im.astype('i2'),axis=1)
 dj=np.diff(im.astype('i2'),axis=2).transpose(0,2,1)
 dif=np.concatenate([di,dj],axis=1)
 rough=np.median(np.abs(dif),axis=(1,2))
 ok=np.maximum((dif>0).sum(2),(dif<0).sum(2))>=20
 edge=np.where(ok,np.abs(np.partition(dif,12,axis=2)[:,:,12]),0).max(axis=1)
 strict=np.where(np.maximum((dif>0).sum(2),(dif<0).sum(2))>=23,np.abs(np.partition(dif,12,axis=2)[:,:,12]),0).max(axis=1)
 dev=np.median(np.abs(im-np.median(im,axis=(1,2),keepdims=True)),axis=(1,2))
 return np.stack((rough,edge,strict,rough/np.maximum(1,dev)),axis=-1)
def independent(im):
 # Express edges via order statistics and roughness via the central sorted pair.
 v=[np.sort(np.diff(a.astype(float),axis=1),axis=2)for a in [im,im.transpose(0,2,1)]]
 step=[np.maximum(np.where(x[:,:,5]>0,x[:,:,12],0),np.where(x[:,:,19]<0,-x[:,:,12],0)).max(1)for x in v]
 ordered=np.sort(np.abs(np.column_stack([x.reshape(len(x),-1)for x in v])),axis=1)
 strict=[np.maximum(np.where(x[:,:,2]>0,x[:,:,12],0),np.where(x[:,:,22]<0,-x[:,:,12],0)).max(1)for x in v]
 med=np.sort(im.reshape(len(im),-1).astype(int),axis=1)[:,312]
 dev=np.sort(abs(im.reshape(len(im),-1)-med[:,None]),axis=1)[:,312]
 rough=ordered[:,599:601].mean(1)
 return np.stack((rough,np.maximum(*step),np.maximum(*strict),rough/np.maximum(1,dev)),axis=-1)
def flags(values):
 r,s,t,q=values.T
 return np.stack([r<=3,r<=2,r<=5,s>=30,s>=20,s>=45,t>=30,(q<=.75)&(r<=3)],axis=-1)
def test(im):
 z=measure(im)
 assert np.array_equal(z,independent(im))
 return flags(z).sum(0)
rng=np.random.default_rng(390170)
n=4096
def shuffled(x):
 return rng.permuted(x.reshape(len(x),-1),axis=1).reshape(x.shape)
def inject(x,d,diag=False):
 # fixed full visible gray step, avoid uint8 wrap
 arr=x.astype(float)
 mask=np.indices((25,25))
 t=mask[1][None,:,:]+(mask[0][None,:,:]-12 if diag else 0)
 where=t>=rng.integers(4,21,(n,1,1))
 arr+=np.where(where,d/2,-d/2)
 return np.clip(arr,1,255).astype('u1')
def calibrate(x,real=False):
 for name,y in [('unmodified',x),('flat',np.full_like(x,123)),('blur1',gaussian_filter(x,(0,1,1))),('blur2',gaussian_filter(x,(0,2,2))),('scrambled blur2',shuffled(gaussian_filter(x,(0,2,2)))),('step60',inject(x,60)),('step20',inject(x,20)),('diagonal60',inject(x,60,True)),('scrambled step',shuffled(inject(x,60)))]:
  count=test(y)
  print(name,count)
  if name=='flat':assert count[0]==n and count[3]==0
  if not real and name=='step60':assert count[3]==n
  if not real and name=='blur2':assert count[0]==n
  if not real and name=='unmodified':assert not count.any()
  if not real and name=='scrambled step':
   assert count[6]<count[3] and count[0]==0
   if seed==390170:assert count[3]==51
  if not real and name=='scrambled blur2':assert count[0]==n and count[7]<count[0]

if __name__=='__main__':
 for seed in (390170,230124):
  print('synthetic control counts rough 3,2,5 then step 30,20,45, strict 30 and relative smooth',seed)
  rng=np.random.default_rng(seed)
  calibrate(np.clip(rng.normal(140,10,(n,25,25)),1,255).astype('u1'))
 a=np.load(loc('warmnative','native.npz','261563e4d413652a0a24e53d0bb0ec9016e39710923d2b002e9732bee795f60e'))
 p=a['pixels'];xy=a['xy']
 offsets=np.array([(0,0)]+[pair for pair in itertools.product((-32,0,32),repeat=2) if any(pair)])
 z=np.stack([p[:,38+y:63+y,38+x:63+x] for x,y in offsets],axis=1)
 print('resampled matched neighbors')
 calibrate(z[:,1:].reshape(-1,25,25)[rng.integers(0,399*8,n)],True)
 c=z.reshape(-1,25,25)
 raw=measure(c);assert np.array_equal(raw,independent(c))
 f=flags(raw).reshape(399,9,-1)
 rows=list(csv.DictReader(open('checks.csv')))
 assert np.array_equal(np.array([float(r['madj'])for r in rows]),raw[:,0])
 assert np.array_equal(np.array([[int(r['offset_x']),int(r['offset_y'])]for r in rows]),np.tile(offsets,(399,1)))
 fields=['saturated','min_sd','min_ratio','stripe']
 s,t,u,v=np.array([[float(r[x])for r in rows]for x in fields])
 # No rounded frozen metrics straddle a cutoff.
 assert not (np.isin(t,1)|np.isin(u,.6)).any()
 h=np.column_stack((s>=32,t<=1,u<=.6,v>=30)).reshape(399,9,-1)
 F=np.concatenate([h,f],axis=2)
 labels=['clip','flat','dark','stripe','smooth3','smooth2','smooth5','step30','step20','step45','strict','relative']
 group=np.array([int(r['group'])for r in rows[::9]])
 assert len(set(group))==3
 print('metrics',*labels)
 print('center',F[:,0].sum(0),'matched',F[:,1:].sum((0,1)))
 print('center min rough max edge',raw[::9,0].min(),raw[::9,1].max())
 print('all min rough max edge',raw[:,0].min(),raw[:,1].max())
 shifts=np.array(list(itertools.product(range(9),repeat=3)))
 null=F[np.arange(399)[None,:],shifts[:,group]].sum(1)
 assert np.array_equal(null[0],F[:,0].sum(0))
 print('shifts of 729 >= center', (null>=null[0]).sum(0),'nonzero', (null>0).sum(0),'max',null.max(0))
 with open('extra.csv','w') as file:
  w=csv.writer(file);w.writerow(['row','off_x','off_y','rough','step','strict_step','relative_rough']+labels)
  for j in range(len(c)):
   w.writerow([j//9,*offsets[j%9],*raw[j],*F.reshape(-1,len(labels))[j].astype(int)])
