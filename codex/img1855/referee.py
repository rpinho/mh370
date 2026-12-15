import numpy as np,json,csv,sys,hashlib
from pathlib import Path
from pyproj import Transformer,Geod
from scipy.optimize import brentq
g=Geod(ellps='WGS84')
fwd=Transformer.from_crs(4979,4978,always_xy=True)
rev=Transformer.from_crs(4978,4979,always_xy=True)
c=json.load(open('centers.json'));raw=json.load(open('sources.json'))
assert len(raw)==18
def locate(k):
 lon,lat=c['x'][k],c['y'][k];phi,lam,za,az=np.radians([lat,lon,c['zen'][k]/100,c['az'][k]/100])
 p=np.array(fwd.transform(lon,lat,0));e=np.array([-np.sin(lam),np.cos(lam),0])
 up=np.array([np.cos(lam)*np.cos(phi),np.sin(lam)*np.cos(phi),np.sin(phi)])
 u=up*np.cos(za)+np.sin(za)*(e*np.sin(az)+np.cross(up,e)*np.cos(az))
 assert abs(np.linalg.norm(u)-1)<1e-10
 for h in [0,3000,11582.4,13000]:
  t=brentq(lambda t:rev.transform(*(p+t*u))[2]-h,-10,30000)
  x,y,z=rev.transform(*(p+t*u));b,_,d=g.inv(lon,lat,x,y)
  R=6371008.8
  sphere=R*(za-np.arcsin(R*np.sin(za)/(R+h)))
  if h==13000:assert abs(d-np.tan(za)*h)>25 # flat estimate previously failed
  assert abs(d-sphere)<.25 and abs(z-h)<1e-5 and (not h or abs(b-np.degrees(az))<.001)
  print(k,h,round(x,6),round(y,6),round(d,2))
def check(z,r):
 i=int(r['center']);lat,lon=c['y'][i],c['x'][i];rad=float(r['radius'])
 y,x=z['latitude'].astype(float),z['longitude'].astype(float)
 D=12742.0176*np.arcsin(np.sqrt(np.sin(np.radians(y-lat)/2)**2+np.cos(np.radians(lat))*np.cos(np.radians(y))*np.sin(np.radians(x-lon)/2)**2))
 img='I04'in z;keys=['I04','I05'] if img else ['M12','M13','M15','M16']
 ok=(z['quality_flag']==0)&np.isin(z['land_water_mask'],[0,6,7])
 for k in keys:ok&=np.isfinite(z[k])&(z[k+'_q']==0)
 ok&=(z['scan_quality'][(np.arange(len(y))+z['origin'][0])//(32 if img else 16)]==0)[:,None]
 core=(D<=rad)&ok;b=(D>=3)&(D<=6)&ok
 assert core.sum()>=1
 a={k:z[k].astype(float)for k in keys}
 a['diff']=a[keys[int(not img)]]-a[keys[1+int(not img)]]
 print(i,rad,'sphere n',core.sum(),b.sum(),'max hot difference K',round(max(abs(a[k][core].max()-np.median(a[k][b])-float(r['hot_'+k]))for k in a),4))
def verify(folder):
 import h5py
 total=0
 for name,files in raw.items():
  z=dict(np.load(name));i,j=z['origin'];m,n=z['longitude'].shape
  sl=np.s_[i:i+m,j:j+n]
  for f,digest in files:
   p=folder/f if (folder/f).is_file() else folder/name[:10]/f
   with p.open('rb')as h:assert hashlib.file_digest(h,'sha256').hexdigest()==digest
   with h5py.File(p)as h:
    for k in ['ev_mid_time','scan_start_time','scan_end_time']+(['HAM_side','scan_quality'] if 'geolocation_data'in h else []):
     np.testing.assert_array_equal(h['scan_line_attributes'][k][:],z[k])
    if 'observation_data'in h:
     g=h['observation_data']
     for b in [q[:3]for q in z if q.endswith('_counts')]:
      cnt=g[b][sl]
      lut=g[b+'_brightness_temperature_lut'][:]
      assert cnt.max()<len(lut)
      a=lut[cnt];a[cnt>int(g[b].attrs['valid_max'][0])]=np.nan
      for key,q in [(b,a),(b+'_counts',cnt),(b+'_q',g[b+'_quality_flags'][sl])]:
       np.testing.assert_array_equal(q,z[key]);total+=q.size
    else:
     for key in ['latitude','longitude','quality_flag','land_water_mask','sensor_zenith','sensor_azimuth']:
      np.testing.assert_array_equal(h['geolocation_data'][key][sl],z[key]);total+=m*n
 print('originals verified',2*len(raw),total)
for k in range(2):locate(k)
z=dict(np.load('2014-03-07.npz'));assert z['HAM_side'][54]==0
rows=list(csv.DictReader(open('observations.csv')))
assert set(raw)-{r['date']+'.npz'for r in rows}=={'2014-03-17.npz','2014-03-18.npz'}
for r in rows:
 if r['date']=='2014-03-07':check(z,r)
assert len(rows)==64
for name in ['2014-03-17.npz','2014-03-18.npz']:
 a=np.load(name);k='I04'if 'I04'in a else 'M13'
 assert (a[k+'_q'][np.hypot(a['latitude']-c['y'][0],a['longitude']-c['x'][0])<.062]>0).all()
if len(sys.argv)>1:verify(Path(sys.argv[1]))
