"""Extract statistics from rotated 400 x 160 m windows (no image fitting)."""
from core import *
import warnings
offsets=np.arange(-8000,8001,50)
centers=np.arange(-8400,8401,50)
edges=centers[8:-8]
assert np.array_equal(edges,offsets)
columns=['range','along5','cross5','along20','cross20','highpass']
nominal=np.isin(abs(offsets),[1700,3400,5100,6800])
candidate=(abs(offsets)>=1000)&((offsets%200==0)|nominal)
def extraction(km,image):
 # Arrays have station, measurement, feature axes.
 patch=np.lib.stride_tricks.sliding_window_view(image.astype(float),32,axis=1)[:,::10,:].transpose(1,0,2)
 assert patch.shape==(len(centers),80,32)
 valid=patch>0; frac=valid.mean((1,2))
 masked=np.where(valid,patch,np.nan)
 z=np.where(valid,patch,0)
 s=nd.gaussian_filter(z,(0,3,3))/np.maximum(1e-8,nd.gaussian_filter(valid.astype(float),(0,3,3)))
 with warnings.catch_warnings():
  warnings.simplefilter('ignore',RuntimeWarning)
  a,b=np.nanpercentile(masked,[90,10],axis=(1,2))
  f=[a-b]
  for d in [1,4]:
   for arr in [masked[:,d:,:]-masked[:,:-d,:],masked[:,:,d:]-masked[:,:,:-d]]:
    f.append(np.nanmedian(abs(arr),axis=(1,2)))
  f.append(np.nanstd(masked-s,axis=(1,2)))
  m=np.nanmean(masked,axis=(1,2))
 depth,slope=terrain(km,centers).T
 center=frac[8:-8]
 def diff(x):return x[8:-8]-.5*(x[:-16]+x[16:])
 def valid3(x):return x[8:-8]&x[16:]&x[:-16]
 good=valid3((frac>=.99)&np.isfinite(depth)&np.isfinite(slope))
 feature=diff(np.log1p(np.array(f).T))
 lon,lat=coords(km,np.array(0.),offsets.astype(float))
 row,col,tile=rc(lon,lat)
 ti=rc(*coords(km,T[:,None],Z[None,:]))[2]
 blocks=np.lib.stride_tricks.sliding_window_view(ti,32,axis=1)[:,::10,:].transpose(1,0,2)[8:-8]
 cross=(blocks!=tile[:,None,None]).any(axis=(1,2))
 return dict(km=np.full(len(offsets),km),offset=offsets,tile=tile,cross=cross,frac=center,good=good,depth=depth[8:-8],slope=slope[8:-8],depthDelta=diff(depth),slopeDelta=diff(slope),brightness=diff(m),mean=m[8:-8],features=feature),set(np.unique(ti))
def compute(training):
 tags=[];blocks=set()
 with np.load(data/'samples.npz') as ds:
  for km,tag in stations():
   if training!=(tag=='train'):continue
   vals,b=extraction(km,ds[str(km)])
   tags.append(vals);blocks|=b
 rows={k:np.array([v[k] for v in tags]) for k in tags[0]}
 return rows,blocks
def dump(training):
 a,b=compute(training);name='development' if training else 'evaluation'
 np.savez_compressed(name+'.npz',**a,blocks=np.array(sorted(b)))
def get(training):
 name='development' if training else 'evaluation'
 with np.load(name+'.npz') as ds:return dict(ds)
if __name__=='__main__':
 import sys
 dump('--test' not in sys.argv)
