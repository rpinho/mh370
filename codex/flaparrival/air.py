from coast import *
import json,shapely as sh
from shapely.geometry import shape
from pyproj import Transformer
p=Path('search-daily.geojson')
out=[]
for rec in json.load(open(p))['features'][:2]:
 a=rec['properties'];day=int(a['start'][-2:])
 assert day in (18,19) and a['end']==a['start'] and not a['track']and a['POD']is None
 target=shape(rec['geometry']);pt=target.centroid
 proj=Transformer.from_crs(4326,f'+proj=aeqd +lon_0={pt.x} +lat_0={pt.y} +ellps=WGS84 +units=m',always_xy=True)
 m=sh.transform(target.segmentize(.01),proj.transform,interleaved=False)
 assert .98<m.area/1e6/a['area_km2']<1.02
 areas={k:m.buffer(k*1e3)for k in [-100,-35,0,35,100]}
 for path in sorted(Path('../west').glob('*.npz')):
  z=np.load(path)['air']
  for offset in [-1,0,1]:
   # 00:20, 06:20, 12:20, 18:20 UTC shifted for time-zone and unknown sortie schedule
   j=(day-17)*4+offset
   x,y=z[j:j+4].transpose(2,0,1)
   assert x.shape==(4,2048*9) and np.isfinite(x).all()
   px,py=proj.transform(x,y)
   ref=sh.intersects_xy(target,x,y)
   for k,geom in areas.items():
    hits=sh.intersects_xy(geom,px,py)
    if k==0:assert (hits!=ref).sum()<4
    count=hits.any(0).reshape(9,2048).sum(1)
    for i,v in enumerate(count):out.append([day,path.stem,offset*6,k,i,2048,v])
save('air','march case offset_hours buffer_km group n overlaps',out)
print(hashlib.sha256(p.read_bytes()).hexdigest())
