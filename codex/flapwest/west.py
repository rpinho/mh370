"""Western Australian shore. Public API lon,lat degrees in 110..124 E and -36..-18 degrees."""
import numpy as np,shapely as sh,ctypes as ct,functools
from pyproj import Transformer,Geod
from pathlib import Path
_base=Path(__file__).resolve().parent
_xy=np.load(_base/'pts.npy');_length=np.load(_base/'lengths.npy')
_indices=np.cumsum(_length)
_fwd=Transformer.from_crs(4979,4978,always_xy=True)
_rev=Transformer.from_crs(4978,4979,always_xy=True)
_g=Geod(ellps='WGS84')
_lib=ct.CDLL(str(_base/'tree.so'))
_lib.create.argtypes=[ct.c_void_p,ct.c_int];_lib.create.restype=ct.c_void_p
_lib.dist.argtypes=[ct.c_void_p,ct.c_void_p,ct.c_int,ct.c_double,ct.c_void_p,ct.c_void_p];_lib.dist.restype=None
def _xyz(lon,lat):
 return np.ascontiguousarray(np.stack(_fwd.transform(lon,lat,np.zeros_like(lon)),axis=-1)/1000)
def _points(lon,lat):
 x,y=np.broadcast_arrays(np.asarray(lon,dtype=float),np.asarray(lat,dtype=float))
 if not ((x>=110)&(x<=124)&(y>=-36)&(y<=-18)).all():raise ValueError('Only finite 110..124 E, -36..-18 lat')
 return x.ravel(),y.ravel(),x.shape
def _mode(mode):
 if mode not in ('all','mainland','islands'):raise ValueError(mode)
 return {'all':(0,len(_xy)),'mainland':(0,_indices[0]),'islands':(_indices[0],len(_xy))}[mode]
@functools.lru_cache(None)
def _tree(mode):
 lo,hi=_mode(mode)
 ok=np.zeros(len(_xy)-1,dtype=bool);ok[lo:hi-1]=True
 ok[_indices[:-1]-1]=False
 k=np.flatnonzero(ok);c=_xyz(*_xy.T)
 seg=np.stack([c[k],c[k+1]],axis=1)
 return _lib.create(seg.ctypes.data,len(seg))
@functools.lru_cache(None)
def _land(mode):
 lo,hi=_mode(mode);regions=[]
 for p in np.split(_xy,_indices[:-1]):
  if lo<=0 and hi>0:regions.append(sh.Polygon(p))
  lo-=len(p);hi-=len(p)
 geo=sh.MultiPolygon(regions)
 if not geo.is_valid:geo=sh.make_valid(geo)
 sh.prepare(geo)
 return geo
def on_land(lon,lat,mode='all'):
 """Boundary-inclusive test. Select 'all' to reject every land point."""
 x,y,shape=_points(lon,lat)
 return np.asarray(sh.intersects_xy(_land(mode),x,y)).reshape(shape)
def _query(x,y,mode,cap=1e6,hit=True):
 c=_xyz(x,y);out=np.empty(len(x));q=np.empty_like(c) if hit else None
 _lib.dist(_tree(mode),c.ctypes.data,len(x),cap,out.ctypes.data,q.ctypes.data if hit else None)
 return out,q
def distance_km(lon,lat,mode='mainland'):
 """Unsigned distance to shoreline, includes on-land distances. Returns NumPy array."""
 x,y,shape=_points(lon,lat);a=np.empty(len(x))
 for i in range(0,len(x),200000):
  j=slice(i,i+200000);_,q=_query(x[j],y[j],mode)
  xx,yy,_=_rev.transform(*(q.T*1000));a[j]=_g.inv(x[j],y[j],xx,yy)[2]/1000
 return a.reshape(shape)
def within(lon,lat,radius_km=50,mode='mainland'):
 """Unsigned shoreline distance <= radius. Apply ~on_land(lon,lat) separately for sea-only."""
 r=float(radius_km)
 if not 0<=r<=1000:raise ValueError(radius_km)
 x,y,shape=_points(lon,lat);out=np.zeros(len(x),bool)
 for i in range(0,len(x),200000):
  j=slice(i,i+200000);d,_=_query(x[j],y[j],mode,r+.02,False)
  margin=.002+r**3/9e8
  out[j]=d<=r
  test=(d>r-margin)&(d<=r+.002)
  if test.any():out[j][test]=distance_km(x[j][test],y[j][test],mode)<=r
 return out.reshape(shape)
