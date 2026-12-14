import glob,json
import numpy as np
import shapely as s
from pyproj import Transformer,Geod
from pathlib import Path
from math import pi
O=s.Point(0,0)
R=18520.
disk=O.buffer(R,quad_segs=512)
G=Geod(ellps='WGS84')
def metric(poly):
 if poly is None or poly.is_empty:return None
 return poly.covers(O), poly.distance(O), s.area(s.intersection(poly,disk))/disk.area
rng=np.random.default_rng(392)
assert metric(None)==metric(s.Polygon())==None
hole=O.buffer(2*R).difference(O.buffer(1.2*R))
assert metric(hole)[2]==0
assert metric(s.box(R,-100,R+10,100))[2]==0
x=rng.uniform(-2,2,6000)
a=np.clip(x,-1,1)
truth=(np.arccos(a)-a*np.sqrt(1-a*a))/pi
polys=s.box(x*R,-3*R,3*R,3*R)
areas=s.area(s.intersection(polys,disk))/disk.area
assert np.max(abs(areas-truth))<1e-6
assert np.array_equal(s.covers(polys,O),x<=0)
idx=rng.permutation(len(x))
assert np.allclose(areas[idx],s.area(s.intersection(polys[idx],disk))/disk.area)
assert abs(metric(s.union_all([polys[0],polys[0]]))[2]-truth[0])<1e-6
print('6000 synthetic offset disks and shuffled geometry, max area error',max(abs(areas-truth)))
def features(f):
 return json.load(open(f))['features']
layers={f:s.geometry.shape(features(f)[0]['geometry']) for f in sorted(glob.glob('phase*.geojson'))}
for t in features("oi-2018-coverage-traced.geojson"):
 if t['properties']['kind']=='covered': layers[t['properties']['site']]=s.geometry.shape(t['geometry'])
for name,lat,lon in [('A',-32.6388,97.3478),('B',-31.6801,95.7251)]:
 print(name,lat,lon)
 tr=Transformer.from_crs(4326,f'+proj=aeqd +lon_0={lon} +lat_0={lat} +ellps=WGS84 +units=m',always_xy=True)
 def project(p):
  return s.transform(s.segmentize(p,.005),tr.transform,interleaved=False)
 u,v=np.meshgrid(np.arange(-R+20,R,40),np.arange(-R+20,R,40))
 m=u**2+v**2<=R*R
 ll=G.fwd(np.full(m.sum(),lon),np.full(m.sum(),lat),np.degrees(np.arctan2(u[m],v[m])),np.hypot(u[m],v[m]))[:2]
 for f,p in layers.items():
  if f.startswith('phase2_sss'):
   # The southern product has a self-intersection. Avoid polygon overlays.
   # Both disks are north of its northernmost latitude; latitudinal bound is rigorous.
   north=p.bounds[3]
   gap=G.inv(lon,lat,lon,north)[2]
   assert lat>north and gap>R
   print(f,'center False disk % 0.0 north edge distance lower bound km',round(gap/1000,3))
   continue
  poly=project(p)
  if not poly.is_valid:
   print('repair',f,s.is_valid_reason(poly))
   poly=s.make_valid(poly)
  center,dist,frac=metric(poly)
  print(f,'center',center,'nearest_km',round(dist/1e3,4),'disk %',round(frac*100,5),end=' ')
  if f.startswith('site'):
   print('stress -3/+3km',*[round(metric(poly.buffer(i))[2]*100,3) for i in [-3000,3000]],end=' ')
  s.prepare(p)
  frac2=s.contains_xy(p,*ll).mean()
  print('grid %',round(frac2*100,5))
  assert abs(frac2-frac)<.001
  coords=s.get_coordinates(s.segmentize(p,.001))
  ds=G.inv(np.full(len(coords),lon),np.full(len(coords),lat),*coords.T)[2]
  if not center: assert abs(ds.min()-dist)<100
 for f in sorted(glob.glob('*.js')):
  st=Path(f).read_text()
  rec=list(json.JSONDecoder().raw_decode(st[st.index('{'):])[0]['data'].values())[0]
  lats,lons=np.array([r[1:3] for r in rec],float).T
  dist=G.inv(np.full_like(lats,lon),np.full_like(lats,lat),lons,lats)[2]
  assert np.isfinite(dist).all() and np.max(abs(dist-np.hypot(*tr.transform(lons,lats))))<1e-5
  print(f,len(rec),'within',sum(dist<=R),'nearest_km',round(dist.min()/1e3,3),rec[dist.argmin()])
