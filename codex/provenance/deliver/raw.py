from audit import *
from bag import *
def run():
 with h5py.File('broken.bag','r') as f:
  raw=f['BAG_root/elevation'][:1400,:1500]
 raw[raw>=0]=np.nan
 x,y=pyproj.Transformer.from_crs(4326,3395,always_xy=True).transform(X,Y)
 i=np.rint((x-10127200)/200).astype(int)
 j=np.rint((y+4292200)/200).astype(int)
 v=(j>=0)&(j<raw.shape[0])&(i>=0)&(i<raw.shape[1])
 a=np.full(X.shape,np.nan)
 a[v]=raw[j[v],i[v]]
 print('Finite cells in full 1400 × 1500 SW crop',np.isfinite(raw).sum())
 print(np.isfinite(a).sum())
 np.savez_compressed('independent.npz',value=a)
if __name__=='__main__':run()
