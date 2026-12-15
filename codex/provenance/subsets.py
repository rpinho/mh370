"""Use only regional rows and selected HDF5 chunks. Native GEBCO and SRTM15+ 15 arcsec pixel grids."""
from remote import *
la0,la1,lo0,lo1=round((-36.25+90)*240),round((-34.45+90)*240),round((90.75+180)*240),round((93.25+180)*240)
lat=(np.arange(la0,la1)+.5)/240-90
lon=(np.arange(lo0,lo1)+.5)/240-180
def extract(k):
 r=Reader(k)
 if k.startswith('S') or k.startswith('B'):
  with h5py.File(r,'r') as f:
   la,lo=('y','x') if 'y' in f else ('lat','lon')
   assert np.allclose(f[la][la0:la1],lat,atol=1e-7)
   assert np.allclose(f[lo][lo0:lo1],lon,atol=1e-7)
   a=f['z'][la0:la1,lo0:lo1]
 else:
  if k=='T26':
   sz=1;offset=1043740;fmt='i1'
   d=r.get(0,offset)
   assert d[:4]==b'CDF\x01' and r.n==offset+86400*43200
   assert np.allclose(np.frombuffer(d,dtype='>f8',offset=6940,count=43200)[la0:la1],lat)
   assert np.allclose(np.frombuffer(d,dtype='>f8',offset=6940+43200*8,count=86400)[lo0:lo1],lon)
  else:
   with h5py.File(r,'r') as f:
    z=f['elevation' if k.startswith('G') else 'tid']
    offset=z.id.get_offset();fmt=z.dtype; sz=fmt.itemsize
    assert np.allclose(f['lat'][la0:la1],lat)
    assert np.allclose(f['lon'][lo0:lo1],lon)
  nrow=86400*sz
  chunk=48
  a=np.concatenate([np.frombuffer(r.get(offset+i*nrow,offset+min(i+chunk,la1)*nrow),fmt).reshape(-1,86400)[:,lo0:lo1] for i in range(la0,la1,chunk)],axis=0)
 print(k,'shape',a.shape,'minmax',a.min(),a.max(),'common',sorted(zip(*np.unique(a,return_counts=True)),key=lambda x:-x[1])[:8],flush=True)
 np.savez_compressed(k+'.npz',lon=lon,lat=lat,z=a)
if __name__=='__main__':
 for k in sys.argv[1:]:extract(k)
