"""Sensitivity to date beyond the main samples, limited to 72 southern rows of original region."""
from subsets import *
for k in ['T20','T22','T25']:
 r=Reader(k)
 if k!='T25':
  off=r.n-86400*43200
  d=r.get(0,off)
  assert d[:4]==b'CDF\x01'
  assert np.allclose(np.frombuffer(d,dtype='>f8',offset=off-129600*8,count=43200)[la0:la1],lat)
  assert np.allclose(np.frombuffer(d,dtype='>f8',offset=off-86400*8,count=86400)[lo0:lo1],lon)
 else:
  with h5py.File(r,'r') as f:
   off=f['tid'].id.get_offset();assert np.allclose(f['lat'][la0:la1],lat) and np.allclose(f['lon'][lo0:lo1],lon)
 a=np.frombuffer(r.get(off+la0*86400,off+(la0+72)*86400),'i1').reshape(-1,86400)[:,lo0:lo1]
 print(k,'shape',a.shape,'common',np.unique(a,return_counts=True),flush=True)
 np.savez_compressed(k+'_southern.npz',z=a,lon=lon,lat=lat[:72])
