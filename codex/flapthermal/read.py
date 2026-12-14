from download import *
import netCDF4 as nc, numpy as np,csv
from pyproj import Geod
from scipy.ndimage import gaussian_filter
cx,cy=92.25,-35.555
lon=np.arange(1072,1106)*.25-179.875
lat=np.arange(202,234)*.25-89.875
LON,LAT=np.meshgrid(lon,lat)
geod=Geod(ellps='WGS84')
az,baz,D=geod.inv(LON*0+cx,LAT*0+cy,LON,LAT);D/=1000
X=D*np.sin(np.deg2rad(az));Y=D*np.cos(np.deg2rad(az))
def save(k,rows):
 with open(k+'.csv','w') as f:
  w=csv.DictWriter(f,list(rows[0]),lineterminator='\n');w.writeheader()
  for r in rows:w.writerow({key:f'{val:.7f}' if isinstance(val,(float,np.floating)) else val for key,val in r.items()})
def read(offset=True):
 data={};files=[]
 for path,u in paths():
  tag=path.name[0];day=int(path.name[1:3])
  if day<7 or day>24:continue
  files.append(dict(name=path.name,url=u,sha=hashlib.sha256(path.read_bytes()).hexdigest()))
  with nc.Dataset(path) as f:
   assert f.start_time[0:8]==f'201403{day:02}' and f.sensor in ('AMSR2','GMI')
   assert np.array_equal(f['lat'][202:234],lat) and np.array_equal(f['lon'][1072:1106],lon)
   ref=(dt.date(2014,3,day)-dt.date(1981,1,1)).days*86400
   assert 0<=int(f['time'][0])-ref<21600 and 64800<int(f['time'][1])-ref<=86400
   assert f['sst_dtime'].units==(f'seconds since 2014-03-{day:02} 00:00:00' if tag=='A' else 'second')
   for k in (0,1):
    def val(n):
     return f[n][k,202:234,1072:1106].astype(float).filled(np.nan)
    t=(val('sst_dtime')+((int(f['time'][0])-ref) if offset else 0))/3600
    z=val('sea_surface_temperature')-273.15
    q=val('quality_level');cl=val('cloud_liquid_water');err=val('sses_standard_deviation')
    assert np.all((q>=4)<=np.isfinite(t))
    data[tag,day,k]=(z,q,t,cl,err)
 save('files',files)
 return data
def use(a,mode):
 z,q,t,cl,err=a
 m=(q>=(4 if mode=='q4' else 5))&np.isfinite(z)&(t>=0)&(t<24)
 if mode=='clear':m&=cl<=.05
 if mode=='smooth':
  u=gaussian_filter(np.where(m,z,0),1);v=gaussian_filter(m.astype(float),1)
  z=np.divide(u,v,out=np.full_like(u,np.nan),where=v>.5)
 return np.where(m,z,np.nan)
def plane(z,x,y):
 a=np.c_[np.ones_like(z),x/100,y/100]
 v=np.linalg.lstsq(a,z,rcond=None)[0]
 return v,z-a@v
def inventory(data):
 rows=[]
 for (tag,day,k),a in data.items():
  raw,q,t,cl,err=a
  for mode in ['q5','q4','clear','smooth']:
   z=use(a,mode);m=np.isfinite(z)
   for rad in (75,100,150,200):
    loc=D<=rad;seen=m&loc
    n=seen.sum();metrics=[np.nan]*9
    if n>=6:
     p,res=plane(z[seen],X[seen],Y[seen]);metrics=[np.median(t[seen]),np.ptp(t[seen]),np.mean(z[seen]),np.std(z[seen]),*p,np.std(res),np.median(err[seen])]
    rows.append(dict(tag=tag,day=day,slot=k,mode=mode,radius=rad,total=loc.sum(),seen=n,rain=((q==2)&loc).sum(),missing=((q==0)&loc).sum(),**dict(zip('hour span mean sd center east north residual error'.split(),metrics))))
 save('coverage',rows)
if __name__=='__main__':
 data=read();inventory(data)
