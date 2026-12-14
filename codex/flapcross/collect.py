import sys
sys.path[:0]=['../../flapgauge/src','../../flapgauge/h5']
from fncm import *
name='new_GL_PR_AD_FNCM.nc'
r=Range(name)
r.server='--fetch' in sys.argv
with h5py.File(r,'r')as h:
 i=slice(1711961,1732886)
 t=h['TIME'][i]
 assert (np.diff(t)>0).all() and np.diff(t).max()<.1
 v={k:h[k][i] for k in ['LONGITUDE','LATITUDE','TIME_QC','POSITION_QC']}
 print(np.unique(v['POSITION_QC'],return_counts=True),np.unique(v['TIME_QC'],return_counts=True))
 for k in ('DEPH','DEPH_QC','EWCT_QC','NSCT_QC','EWCT','NSCT'):
  v[k]=h[k][i,:21]
  print(k,v[k].shape,flush=True)
 np.savez('ship.npz',time=t,**v)
