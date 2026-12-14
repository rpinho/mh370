import numpy as np,h5py
from pathlib import Path
def run():
 raw=sorted([Path(l.split('  ')[1]) for f in ['RAW','MODE_RAW'] for l in Path(f).read_text().splitlines()if l.endswith('L1A.nc')])
 seen=set();meta=[];data=[]
 for ix,p in enumerate(raw):
  with h5py.File(p)as f:
   na=f['scan_line_attributes'];d=f['onboard_calibration_data']
   seq=d['DNB_sequence'][:];h=na['HAM_side'][:];num=na['VIIRS_scan_number'][:]
   z=np.stack([d[key+'_DNB'][:,:,:32]for key in ('BB','SV')],axis=1).reshape(-1,2,16,2,16)
   for k in np.where((seq>=5)&(seq<=32)&(h<2))[0]:
    n=int(num[k])
    if n in seen:continue
    seen.add(n)
    if z[k].min()<0 or z[k].max()>16383:continue
    meta.append([ix,k,n,h[k],seq[k]])
    data.append(z[k])
 np.savez_compressed('black.npz',meta=meta,x=data,names=[str(p)for p in raw])
 print('cal files scans shape',len(raw),len(meta),np.shape(data))
if __name__=='__main__':run()
