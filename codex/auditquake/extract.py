import numpy as np,env as E,sys,json
from pathlib import Path
from scipy.interpolate import RegularGridInterpolator
E.DATA=sys.argv[1]
assert (Path(E.DATA)/'bathy_mosaic_30s.npy').exists()
with np.load('tail.npz')as d:
 T=RegularGridInterpolator((np.asarray(d['latitude'][:]),np.asarray(d['longitude'][:])),np.asarray(d['altitude'][:],float),bounds_error=False,fill_value=np.nan)
original=E.elevation
for name,s in json.load(open('stations.json')).items():
 if name not in ['HA01','HA08S']:continue
 args=s['lat'],s['lon'],-42.813,124.688
 E.elevation=original
 v=E.path_env(*args);np.savez_compressed(name+'_v1.npz',**v)
 def hybrid(y,x):
  z=original(y,x);bad=np.where(~np.isfinite(z))[0]
  assert len(bad)>0 and np.array_equal(bad,np.arange(bad[0],len(x)))
  assert np.all(x[bad]>125)
  z[bad]=T((y[bad],x[bad]));return z
 E.elevation=hybrid
 e=E.path_env(*args,extend_m=45000.)
 k=np.flatnonzero(e['lons']>125)[0];assert e['r'][k-1]-e['dist']>21000
 print(name,k,e['r'][k-1]-e['dist'],e['zb'][k-1:],flush=True)
 np.savez_compressed(name+'_v2.npz',**e,tail=k)
