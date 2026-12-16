import sys,numpy as np,hashlib
from pathlib import Path
r=Path(sys.argv[1])
d=r/'flapnative/src'
v=r/'flapwindqc/src/valid_508.npz'
with open('inputs.txt','w') as out:
 for f in [v,d/'u.npy',d/'v.npy',d/'times.npy',d/'sources.csv']:
  with f.open('rb') as src:print(hashlib.file_digest(src,'sha256').hexdigest(),f.name,file=out)
t=np.load(d/'times.npy')
m=slice(6,123)
assert np.array_equal(t[m],np.arange(117)-.5)
u,vv=[np.load(d/(k+'.npy'),mmap_mode='r')[m,10:351,300:921] for k in 'uv']
z=np.load(v)
assert np.array_equal(z['day6'][1:461],np.arange(460)*.25)
assert (z['utc6'][1:461]==np.datetime64('2014-03-08T00')+np.arange(460)*np.timedelta64(6,'h')).all()
wind=np.stack([z[k+'6'][1:461] for k in 'uv'],-1)
assert np.isfinite(wind).all()
np.savez_compressed('inputs.npz',wind=wind,x=z['lon'],y=z['lat'],ocean=np.stack([u,vv],-1),t=t[m])
