from pathlib import Path
import datetime as dt,sys,re,numpy as np,hashlib,csv
from pyproj import Geod
from scipy.interpolate import RegularGridInterpolator
root=Path('../..')
source=root/'flapgauge/src/fncm_firstbin.csv'
directory=root/'flapshipflow/src/data'
basetime=dt.datetime(1979,1,1,tzinfo=dt.timezone.utc)
def day(t):return (dt.datetime.fromisoformat(t)-basetime).total_seconds()/86400
def check(freeze=False):
 files=[source]+[directory/f'{k}{m}_{z}'for k in 'uv'for m in [11,12]for z in [0,8]]
 h=''.join(f'{hashlib.sha256(f.read_bytes()).hexdigest()}  {f}\n'for f in files)
 if freeze:Path('manifest.sha256').write_text(h)
 assert Path('manifest.sha256').read_text()==h
def decode(name):
 h,b=(directory/name).read_bytes().split(b'Data:\n',1)
 assert ('Int16 '+name[0]+'[').encode()in h
 units=re.findall(rb' = (\d+)',h);shape=tuple(map(int,units[:4]));assert units[:4]==units[4:]
 assert shape[2:]==(121,121)
 def read(dtype,count):
  nonlocal b
  assert np.all(np.frombuffer(b,dtype='>u4',count=2)==count)
  a=np.frombuffer(b,dtype=dtype,count=count,offset=8)
  b=b[8+a.nbytes:];return a.astype(float)
 a=read('>i4',np.prod(shape)).reshape(shape)
 assert a.min()>=-32768 and a.max()<=32767
 a[a==-32768]=np.nan
 axis=[read('>f8',n)for n in shape]
 assert not b and all(np.all(np.diff(e)>0)for e in axis)
 return axis,a*.0003051851
def model():
 comps=[];ref=None
 for k in 'uv':
  parts=[];times=[]
  for m in ['11','12']:
   a,x=decode(k+m+'_0');b,y=decode(k+m+'_8')
   assert all(np.array_equal(a[i],b[i])for i in [0,2,3])
   ax=[a[0],np.r_[a[1],b[1]],a[2],a[3]]
   assert np.allclose(ax[1],[2.5,48.454975,56.718006])
   if parts:assert all(np.array_equal(q,w)for q,w in zip(grid,ax[1:]))
   grid=ax[1:]
   times.append(a[0]);parts.append(np.concatenate([x,y],axis=1))
  full=[np.concatenate(times),*grid]
  if ref is not None:assert all(np.array_equal(q,w)for q,w in zip(ref,full))
  ref=full;comps.append(np.concatenate(parts))
 assert np.allclose(np.diff(ref[0]),1)
 return ref,np.stack(comps,axis=-1)
def ship():
 a=np.genfromtxt(source,delimiter=',',names=True,dtype=None,encoding='utf8')
 t=np.array([day(q)for q in a['time']])
 assert np.all(np.diff(t)>0)
 good=(a['ew_qc']==1)&(a['ns_qc']==1)&(a['depth_qc']==1)
 assert np.all(good==a['good'])
 valid=good&(abs(a['depth_m']-52.34)<.0001)&(t>=day('2014-12-01T00:00Z'))&(t<day('2014-12-04T00:00Z'))
 g=Geod(ellps='WGS84')
 jj=np.arange(len(t));l=np.maximum(0,jj-1);r=np.minimum(len(t)-1,jj+1)
 az,_,m=g.inv(a['longitude'][l],a['latitude'][l],a['longitude'][r],a['latitude'][r])
 speed=m/((t[r]-t[l])*86400);v=np.deg2rad(az)
 forward=np.c_[np.sin(v),np.cos(v)];right=np.c_[np.cos(v),-np.sin(v)]
 obs=np.c_[a['ew_ms'],a['ns_ms']]
 coord=np.c_[t,a['depth_m'],a['latitude'],a['longitude']]
 return a[valid],coord[valid],obs[valid],forward[valid],right[valid],speed[valid]
if __name__=='__main__':
 check('--freeze'in sys.argv)
 axes,m=model()
 print([(a[0],a[-1])for a in axes],basetime+dt.timedelta(days=axes[0][0]))
 a,q,o,f,r,v=ship();print(len(a))
 for l in [0,1]:
  s=a['local']==l;print(l,s.sum(),a['time'][s][[0,-1]],np.percentile(v[s],[0,25,50,75,100]),np.rad2deg(np.percentile(np.arctan2(*f[s].T),[0,25,50,75,100])),np.percentile(a['km_center'][s],[0,100]))
  fe=RegularGridInterpolator(axes,m,bounds_error=False)
  print('raw',o[s].mean(axis=0),'pred',np.nanmean(fe(q[s]),axis=0),'valid',np.isfinite(fe(q[s])).all(axis=1).sum())
