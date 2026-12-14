from pathlib import Path
import h5py,numpy as np,hashlib,datetime as dt,json
X,Y=94.1292,5.3686
def cut(path):
 ref=path.name.split('.')[1:4]
 geo=next(path.parent.glob('VNP03DNB.'+'.'.join(ref)+'.*.nc'))
 with h5py.File(path)as o,h5py.File(geo)as g:
  G=g['geolocation_data'];D=o['observation_data']
  X0=G['longitude'][:];Y0=G['latitude'][:]
  d=np.hypot((X0-X)*110,(Y0-Y)*110)
  i,j=map(int,np.unravel_index(d.argmin(),d.shape))
  if d[i,j]>3:print('out',path.name,d[i,j]);return
  a,b=max(i-112,0),max(j-112,0)
  sl=np.s_[a:i+113,b:j+113]
  z={k:G[k][sl]for k in ['longitude','latitude','sensor_zenith','sensor_azimuth','solar_zenith','lunar_zenith','quality_flag','land_water_mask','height']}
  z['org']=np.array([a,b]);z['row']=np.array([i,j])
  for k in ['DNB_observations','DNB_quality_flags']:z[k]=D[k][sl]
  for k in ['scan_start_time','scan_end_time','ev_mid_time','HAM_side','scan_quality']:z[k]=g['scan_line_attributes'][k][:]
  for k in ['scan_quality_flags','scan_state_flags']:z[k]=o['scan_line_attributes'][k][:]
  assert np.max(abs(o['scan_line_attributes/ev_mid_time'][:]-z['ev_mid_time']))<.00001
  s=dt.datetime(1993,1,1)+dt.timedelta(seconds=float(z['ev_mid_time'][i//16])-8.)
  outfile=s.date().isoformat()+'.npz'
  np.savez_compressed(outfile,**z)
  print(outfile,i,j,d[i,j],s,flush=True)
  return [outfile,[[q.name,hashlib.sha256(q.read_bytes()).hexdigest()] for q in [path,geo]]]
if __name__=='__main__':
 z=[cut(p)for p in sorted(Path('../raw').glob('VNP02DNB.*.nc'))]
 Path('files.json').write_text(json.dumps(dict(a for a in z if a is not None),indent=2)+'\n')
