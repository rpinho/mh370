from native import *
from pyproj import Transformer
from scipy.ndimage import label
import shapely as s
P=93.20250324,-34.56129070
projection=f'+proj=aeqd +lat_0={P[1]} +lon_0={P[0]} +datum=WGS84 +units=m'
tf=Transformer.from_crs(4326,projection,always_xy=True)
back=Transformer.from_crs(projection,4326,always_xy=True)
def cuts(z):
 d=np.diff(np.pad((z>0).astype(np.int8),((0,0),(1,1))),axis=1)
 i,j=np.where(d==1);a,b=np.where(d==-1)
 assert np.array_equal(a,i)
 return i,j,b
def blocks(z):
 i,j,b=cuts(z)
 return s.box(j,i,b,i+1)
def tests():
 rng=np.random.default_rng(20261213)
 x,y=np.meshgrid(np.arange(24)+.5,np.arange(24)+.5)
 q=0;good=0
 for r,cx,cy in rng.uniform([2,9,9],[8,15,15],(4096,3)):
  m=(x-cx)**2+(y-cy)**2>r*r
  v=s.union_all(blocks(m))
  assert v.is_valid and v.area==m.sum()
  assert v.distance(s.Point(cx,cy))>=r-.71
  q+=v.distance(s.Point(0,0))<r-.71
  good+=v.distance(s.Point(cx,cy))<=r+.71
 assert good==4096 and q==4096
 print('4096 disks exact area, radius within 1 pixel, shifted negatives')
def layer(k,L,T,dx,dy,z):
 # exact horizontal row runs between native boundaries
 i,j,b=cuts(z)
 part=s.box(L+dx*j,T-dy*(i+1),L+dx*b,T-dy*i)
 w=s.union_all(part)
 assert w.is_valid
 assert abs(w.area-(z>0).sum()*dx*dy)<1e-9
 return w
def pieces():
 clip=s.box(P[0]-.029,P[1]-.024,P[0]+.029,P[1]+.024)
 patches=[]
 for k,(L,T,dx,dy,z)in enumerate(load()):
  assert s.contains(s.box(L,T-dy*z.shape[0],L+dx*z.shape[1],T),clip)
  q=layer(k,L,T,dx,dy,z)
  patches.append(q.intersection(clip))
 return patches,clip
def component(geom,origin):
 return next(g for g in s.get_parts(geom)if g.contains(origin))
def meters(g):return s.transform(g,tf.transform,interleaved=False)
def diagnostics(patches,clip):
 anchor=s.Point(*P)
 for drop in [None,0,1,2,3]:
  q=component(clip.difference(s.union_all([a for i,a in enumerate(patches)if i!=drop])),anchor)
  assert q.is_valid
  z=meters(q)
  area=g.geometry_area_perimeter(s.orient_polygons(q))[0]/1e6
  print('drop',drop,'open',q.intersects(clip.boundary),'area',area,'projected',z.area/1e6,'center radius',z.boundary.distance(s.Point(0,0)),flush=True)
  if drop is None:best=z
 s.to_geojson(best)
 print('holes',len(best.interiors),'bounds',best.bounds)
 Path('component.wkb').write_bytes(s.to_wkb(best))
 line=s.maximum_inscribed_circle(best,tolerance=.2)
 print('max inscribed radius',line.length,'local center',line.coords[0],back.transform(*line.coords[0]))
 for d in [900,950,990,1000,1010,1020,1030]:
  cut=best.buffer(-d,quad_segs=80)
  print('erosion',d,cut.area,len(s.get_parts(cut)),cut.bounds)
def neighbors():
 for step in [7,4]:
  a=np.arange(-2600,2601,step)
  x,y=back.transform(*np.meshgrid(a,a));p=pixel(x,y)
  for sign in [1,2]:
   for adj in [False,True]:
    z=~np.any(p>int(adj),-1);b,n=label(z,np.ones((3,3))if sign==2 else None)
    i=np.argmin(abs(a));c=b==b[i,i]
    print(step,sign,int(adj),'touch border',c[0].any()or c[-1].any()or c[:,0].any()or c[:,-1].any(),'area',c.sum()*step**2/1e6)
if __name__=='__main__':
 tests()
 diagnostics(*pieces())
 neighbors()
