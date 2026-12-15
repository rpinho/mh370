from source import *
import hashlib,datetime as dt,json,sys
X,Y=94.1292,5.3686
def scan(p):
 with h5py.File(p)as f:
  g=f['geolocation_data']
  # coarse 16-pixel decimation with mandatory 45 km margin
  x=g['longitude'][::16,::16];y=g['latitude'][::16,::16]
  d=np.hypot((x-X)*110,(y-Y)*110)
  if d.min()>45:return
  a,b=[i*16 for i in np.unravel_index(d.argmin(),d.shape)]
  sl=np.s_[max(a-212,0):a+213,max(b-212,0):b+213]
  xx=g['longitude'][sl].astype(float);yy=g['latitude'][sl].astype(float)
  ds=np.hypot((xx-X)*110,(yy-Y)*110)
  if ds.min()>3:return
  l,r=np.unravel_index(ds.argmin(),ds.shape);i,j=sl[0].start+l,sl[1].start+r
  z={key:g[key][sl] for key in ['latitude','longitude','sensor_azimuth','sensor_zenith','quality_flag','land_water_mask']}
  z['origin']=np.array([sl[0].start,sl[1].start])
  for key in ['ev_mid_time','scan_start_time','scan_end_time','HAM_side','scan_quality']:
   z[key]=f['scan_line_attributes'][key][:]
  z['orbit']=f['navigation_data/orb_pos_ev_mid'][:]
  t=dt.datetime(1993,1,1)+dt.timedelta(seconds=float(z['ev_mid_time'][i//32])-8.)
  print(p.name,i,j,ds.min(),t,z['sensor_zenith'][l,r]/100,flush=True)
  q=next(p.parent.glob('VNP02IMG.'+'.'.join(p.name.split('.')[1:3])+'.*.nc'))
  with h5py.File(q)as o:
   assert np.allclose(z['ev_mid_time'],o['scan_line_attributes/ev_mid_time'][:],atol=.00001,rtol=0)
   for b in ['I04','I05']:
    B=o['observation_data'][b];u=B[sl];valid=int(B.attrs['valid_max'][0])
    qf=o['observation_data'][b+'_quality_flags'][sl];lut=o['observation_data'][b+'_brightness_temperature_lut'][:]
    assert valid<len(lut) and u.max()<len(lut)
    good=u<=valid
    z[b]=np.where(good,lut[np.minimum(valid,u)],np.nan)
    z[b+'_q']=qf
    z[b+'_counts']=u
    z[b+'_f']=np.r_[B.attrs['scale_factor'],B.attrs['add_offset']]
  name=(dt.datetime(2014,1,1)+dt.timedelta(days=int(p.name.split(".")[1][-3:])-1)).date().isoformat()+'.npz'
  np.savez_compressed(name,**z)
  return [name,[[f.name,hashlib.sha256(f.read_bytes()).hexdigest()]for f in [p,q]]]
if __name__=='__main__':
 data=[]
 for p in sorted(root.glob('VNP03IMG.*.nc'),key=lambda k:('A2014066.1854'not in k.name,k.name)):
  a=scan(p)
  if a is not None:data.append(a)
 assert len(data)==len(dict(data))==18
 Path('sources.json').write_text(json.dumps(dict(data),indent=2)+'\n')
