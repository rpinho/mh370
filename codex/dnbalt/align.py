import numpy as np,h5py,glob,hashlib
from pathlib import Path
def match(source,dest):
 t=np.abs(dest[:,None]-source[None,:])
 i=t.argmin(axis=1);err=t.min(axis=1)
 assert np.all(err<.001) and len(set(i))==len(i)
 return i
def controls():
 rng=np.random.default_rng(208)
 s=np.arange(203)*1.786;t=s[1:]
 for j in range(4096):
  u=rng.integers(1,202);a=s[u]+rng.uniform(-.00095,.00095)
  z=rng.permutation(s)
  assert z[match(z,np.array([a]))][0]==s[u]
  try:match(z,np.array([a+rng.uniform(.005,1.7)]))
  except AssertionError:pass
  else:raise ValueError()
 print('time matches 4096 / rejected displaced 4096')
def extract():
 x=Path('../raw/SNPP_VIIRS.20140307T185400.L1A.nc')
 y=Path(glob.glob('../../dnb1855/raw/VNP02DNB.A2014066*.nc')[0])
 assert hashlib.sha256(x.read_bytes()).hexdigest()=='d8d3a601849c849de77da481bcf73fa8dea507577114c9eaa4de4323c622a1a2'
 for p in (x,y):print(p.name,p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest())
 a=h5py.File(x);b=h5py.File(y)
 assert a.attrs['orbit_number'][0]==b.attrs['orbit_number'][0]==12221
 ss=a['scan_line_attributes'];ts=b['scan_line_attributes']
 sa=ss['scan_start_time'][:];sb=ts['scan_start_time'][:]
 print('scan starts',sa[:2],sb[:2],len(sa),len(sb))
 i=match(sa,sb)
 print('offsets',np.unique(i-np.arange(len(i)),return_counts=True))
 print('start errors',np.abs(sa[i]-sb).max(),'end errors',np.abs(ss['scan_end_time'][:][i]-ts['scan_end_time'][:]).max())
 da=dict(a=sa,b=sb,ae=ss['scan_end_time'][:],be=ts['scan_end_time'][:],idx=i,ham=ss['HAM_side'][:][i],num=ss['VIIRS_scan_number'][:][i],flags=ts['scan_state_flags'][:],quality=ts['scan_quality_flags'][:],mid=ts['ev_mid_time'][:])
 print('HAM vs state',np.unique(np.c_[da['ham'],da['flags']],axis=0,return_counts=True))
 print('target',i[54],{k:v[54]for k,v in da.items()if len(v)==202})
 for k in ['HGS','MGS','LGS']:
  dat=a['earth_view_data/EV_DNB_'+k][:,:,1260:1361][i]
  print(k,dat.shape,'ranges',dat.min(),dat.max(),'central',dat[54,8:12,48:53])
  da[k]=dat
 da["opp"]=a["earth_view_data/EV_DNB_HGS"][:,:,2703:2804][i][:,:,::-1]
 da['rad']=b['observation_data/DNB_observations'][:,1260:1361].reshape(-1,16,101)
 da['q']=b['observation_data/DNB_quality_flags'][:,1260:1361].reshape(-1,16,101)
 print('L1B',da['rad'][54,8:12,48:53]*1e9)
 np.savez_compressed('data.npz',**da)
if __name__=='__main__':controls();extract()
