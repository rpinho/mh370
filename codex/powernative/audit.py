import csv,numpy as np,hashlib,sys
from pathlib import Path
from pyproj import Geod
geo=Geod(ellps='WGS84')
def validate(y):
 return (y==0).reshape(len(y),-1).any(1),np.ptp(y,axis=(1,2))==0
rng=np.random.default_rng(2408)
z=rng.integers(1,256,size=(4096,17,17),dtype='u1')
assert not any(q.any()for q in validate(z))
z[np.arange(len(z)),rng.integers(17,size=len(z)),rng.integers(17,size=len(z))]=0
assert validate(z)[0].all() and not validate(z)[1].any()
assert validate(np.broadcast_to(z[:,:1,:1],z.shape))[1].all()
def fetch(fn):
 v=np.load(fn);L,T,dx,dy=v['ref'];xy=v['xy'];pixels=v['pixels']
 assert pixels.shape==(len(xy),101,101)
 i,j=np.meshgrid(np.arange(-50,51),np.arange(-50,51))
 ids=((xy[:,1,None,None]+j)*10000000+xy[:,0,None,None]+i).ravel()
 ind=np.argsort(ids)
 d=np.diff(ids[ind])==0
 assert not np.any(np.diff(pixels.ravel()[ind])[d])
 return v['ref'],xy,pixels,ids
ref,xy,y,ids=fetch('native.npz')
L,T,dx,dy=ref
assert len(y)==105
r=list(csv.DictReader(open('mapped.csv')))
x0,y0=np.array([(float(p['lon']),float(p['lat']))for p in r]).T
x1,y1=L+(xy[:,0]+.5)*dx,T-(xy[:,1]+.5)*dy
dist=geo.inv(x0,y0,x1,y1)[2]
assert np.all(abs(x1-x0)<dx/2) and np.all(abs(y1-y0)<dy/2)
bad,flat=validate(y)
print('total, distinct pixels, repeats',len(ids),len(np.unique(ids)),len(ids)-len(np.unique(ids)))
print('no-data, uniform, range, min unique',int(bad.sum()),int(flat.sum()),y.min(),y.max(),min(len(np.unique(t))for t in y))
print('max center offset m',round(float(max(dist)),4))
assert not bad.any() and not flat.any()
assert len(list(open('ranges.txt')))==15
if len(sys.argv)>1:
 root=Path(sys.argv[1])
 for line in Path('ranges.txt').read_text().splitlines():
  d,k=line.split()
  assert hashlib.sha256((root/k).read_bytes()).hexdigest()==d
 print('verified 15 raw ranges')
