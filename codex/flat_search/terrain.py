"""Regrid nothing. Preserve native 150 m Web Mercator cell samples at every test block."""
from acquire import *
from tags import pages
import zlib
def save(name,rows,keys=None):
 with open(name+'.csv','w') as f:
  w=csv.DictWriter(f,fieldnames=keys or list(rows[0]));w.writeheader();w.writerows(rows)
def scale(x,y,r):
 return geo.inv(x,y,x+r.dx,y)[2]/r.dx,geo.inv(x,y,x,y+r.dy)[2]/r.dy
def controls():
 return ['FE0086','FE0152','FS0056','FE0150','FD0078','FE0116']
def sites():
 out={int(b):xy(raster(1),b) for b in targets()}
 for f in json.load(open(root/'contacts'/'p2.geojson'))['features']:
  name=f['properties']['CONTACT_RE'].split('_')[0]
  if name in controls():out[name]=tuple(f['geometry']['coordinates'])
 return out
def crops():
 path=root/'records'/'grid'
 d=path.with_suffix('.tif').read_bytes();T=next(pages(str(path)))
 assert T[259][0]==8 and T[317][0]==1 and T[339][0]==3 and T[322][0]==512 and b'Pseudo-Mercator' in bytes(T[34737])
 x0,y0=T[33922][3:5];p=T[33550][0];n=(int(T[256][0])+511)//512
 tr=pyproj.Transformer.from_crs(4326,3857,always_xy=True)
 @lru_cache(maxsize=96)
 def tile_(b):
  off,size=int(T[324][b]),int(T[325][b])
  return np.frombuffer(zlib.decompress(d[off:off+size]),dtype='<f4').reshape((512,512))
 allc={}
 for key,(lon,lat) in sites().items():
  u,v=tr.transform(lon,lat);i=((u-x0)//p+np.arange(-15,16)).astype(int);j=((y0-v)//p+np.arange(-15,16)).astype(int)
  h=np.array([[tile_(w//512*n+e//512)[w%512,e%512] for e in i] for w in j])
  h[h< -1e30]=np.nan
  x,y=tr.transform(x0+(i+.5)*p,y0-(j+.5)*p,direction='INVERSE')
  k,l=scale(lon,lat,raster(1))
  allc[str(key)]=np.vstack([(x-lon)*k,(y-lat)*l,h])
 np.savez_compressed('relief.npz',**allc)
def coverage():
 old=references();oldLoc=np.array([xy(raster(i),b) for i,b in old if i<3])
 prior=np.array([t['geometry']['coordinates'] for t in json.load(open(root/'contacts'/'p2.geojson'))['features']])
 rows=[]
 for key,(x,y) in sites().items():
  if not isinstance(key,int):continue
  def dist(loc):return geo.inv(np.full(len(loc),x),np.full(len(loc),y),*loc.T)[2].min()
  lod=dist(oldLoc);lc=dist(prior)
  assert (1,key) not in old
  r=raster(1);s,t=scale(x,y,r)
  au=idx(raster(0),x,y)
  rows.append(dict(block=key,lon=x,lat=y,dt_present=int(tile(1,key).exists()),au_center=au,au_decoded=int(tile(0,au).exists()),previous_tile_m=round(lod,1),archive_m=round(lc,1),km2=round(s*t*r.dx*r.dy*512**2/1e6,5)))
 save('coverage',rows)
if __name__=='__main__':crops();coverage()
