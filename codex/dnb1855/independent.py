from contrast import *
from datetime import datetime,timedelta
import hashlib
def run():
 table=list(csv.DictReader(open('dates.csv')))
 assert len(table)==18
 for r in table:
  name=r['date']+'.npz';z=np.load(name)
  p=z['row']-z['org'];r0,c0=p
  x,y=z['longitude'].astype(float),z['latitude'].astype(float)
  good=(z['DNB_quality_flags']==0)&(z['quality_flag']==0)&(z['DNB_observations']>=0)&(z['DNB_observations']<.04)
  V=np.where(good,z['DNB_observations'].astype(float)*1e9,np.nan)
  l,b=np.radians(x),np.radians(y)
  S=12742*np.arcsin(np.hypot(np.sin((b-np.radians(Y))*.5),np.sin((l-np.radians(X))*.5)*np.sqrt(np.cos(b)*np.cos(np.radians(Y)))))
  assert np.unravel_index(S.argmin(),S.shape)==(r0,c0)
  T=datetime(1993,1,1)+timedelta(seconds=float(z['ev_mid_time'][z['row'][0]//16])-8)
  assert str(T.date())==r['date']
  if r['date']!='2014-03-07':continue
  print(T,'scan duration',np.diff([z[k][54]for k in ['scan_start_time','scan_end_time']]))
  assert z['row'].tolist()==[873,1310] and z['scan_quality'][54]==z['scan_quality_flags'][54]==0
  assert 873//16==874//16 and z['land_water_mask'][r0,c0]==z['land_water_mask'][r0+1,c0]
  for d in [S,distance(X,Y,x,y)]:
   bg=V[(d>=3)&(d<=6)]
   med=np.median(bg);sigma=np.median(abs(bg-med))*1.4826
   zscore=(V-med)/sigma
   found=[]
   for i,j in zip(*np.where(d<=1)):
    for dy,dx in [(1,0),(0,1),(-1,0),(0,-1)]:
     found.append(min(zscore[i,j],zscore[i+dy,j+dx]))
   print('ring, peak and pair',len(bg),round(zscore[r0,c0],5),round(max(found),5))
   assert 4<max(found)<5
  assert abs(max(found)-float(r['pair1']))<1e-7
 print('other nights max peak1 and pair1',*[max(float(r[k])for r in table if r['date']!='2014-03-07')for k in ['peak1','pair1']])
def full(root):
 import h5py
 count=0
 for k,a in json.load(open('files.json')).items():
  z=np.load(k);u,v=z['org'];h,w=z['latitude'].shape
  for name,sha in a:
   assert hashlib.sha256((Path(root)/name).read_bytes()).hexdigest()==sha
   with h5py.File(Path(root)/name)as f:
    for n in (['geolocation_data/'+j for j in ['latitude','longitude','sensor_zenith','sensor_azimuth','quality_flag']]if '03DNB'in name else ['observation_data/DNB_observations','observation_data/DNB_quality_flags']):
     data=f[n][:]
     assert np.array_equal(z[n.split('/')[1]],data[u:u+h,v:v+w],equal_nan=True)
     count+=w*h
 print('raw cells',count)
if __name__=='__main__':
 import sys
 run()
 if len(sys.argv)>1:full(sys.argv[1])
