import gzip,json,zlib,numpy as np
from pyproj import Transformer,Geod
from shapely.geometry import shape,Point
pts=[(89.9022777132,-38.0210363351),(89.9116724587,-38.0158554496)]
def xy(grid,x,y):
 a,b,u,v,w,h=grid
 return np.floor((x-a)/u).astype(int),np.floor((b-y)/v).astype(int)
def coords(grid,i,j):
 a,b,u,v,w,h=grid
 return a+u*(i+.5),b-v*(j+.5)
def controls():
 rng=np.random.default_rng(4820)
 grid=90,-38,.000055,.000046,512,512
 i,j=rng.integers(0,512,size=(2,4096))
 x,y=coords(grid,i,j)
 a,b=xy(grid,x,y)
 assert np.all((a==i)&(b==j))
 m=(a==np.roll(i,56))&(b==np.roll(j,56))
 assert m.sum()==0
 assert sum(v>1 for v in [71])==1 and sum(v>1 for v in [43,2])!=1
 print('4096 roundtrips and 4096 shuffled coordinate rejects')
controls()
d=dict(np.load('sample.npz'));db=dict(np.load('depth.npz'))
geod=Geod(ellps='WGS84')
mv=Transformer.from_crs(4326,3857,always_xy=True)
reg=[(r['properties'],shape(r['geometry']).buffer(0))for r in json.load(gzip.open('register.json.gz'))['features']]
for x,y in pts:
 print('coordinate',x,y)
 for p,g in reg:
  if g.covers(Point(x,y)):print('covers',p['GAID'],p['BATHY_TYPES'],p['GEBCO_TID'])
 i,j=xy(db['grid'],*mv.transform(x,y));print('depth',db['data'][j,i])
 for k in range(4):
  grid=d[f'grid{k}_0'];overview=d[f'grid{k}_3'];i,j=xy(grid,x,y);ii,jj=xy(overview,x,y)
  if k>=2:
   assert not (0<=i<grid[4] and 0<=j<grid[5]);continue
  assert (jj//512)*int(np.ceil(overview[4]/512))+ii//512==[1305,1317][k]
  over=d[f'over{k}'][jj%512,ii%512]
  u,v=np.meshgrid(i+np.arange(-28,29),j+np.arange(-28,29))
  xx,yy=coords(grid,u,v)
  dist=geod.inv(xx,yy,xx*0+x,yy*0+y)[2]
  ids=v//512*int(np.ceil(grid[4]/512))+u//512
  z=np.zeros_like(ids)
  for idx in np.unique(ids):
   a=np.frombuffer(zlib.decompress(d[f'native{idx}']),dtype=np.uint8).reshape(512,512)
   take=ids==idx;z[take]=a[v[take]%512,u[take]%512]
  uv=xy(overview,xx,yy);par=(uv[0]==ii)&(uv[1]==jj)
  cx,cy=coords(overview,ii,jj)
  assert np.array_equal(par,(abs(xx-cx)<overview[2]/2)&(abs(yy-cy)<overview[3]/2))
  assert (dist<100).sum()>1200
  near=np.unravel_index(np.argmin(dist),dist.shape);assert near==(28,28)
  print(['AUV','DT'][k],i,j,'overview',over,'native',z[28,28],'under',int((z[par]>0).sum()),'/',par.sum(),'disk',int((z[dist<=100]>0).sum()),'/',(dist<=100).sum(),'nearest',dist[z>0].min()if z.any()else '>100','min/max',z.min(),z.max())
tc=dict(np.load('tid.npz'))
for x,y in pts:
 a=np.argmin(abs(tc['lon']-x));b=np.argmin(abs(tc['lat']-y))
 xx,yy=np.meshgrid(tc['lon'],tc['lat'])
 dst=geod.inv(xx,yy,xx*0+x,yy*0+y)[2]
 assert np.unravel_index(dst.argmin(),dst.shape)==(b,a)
 assert max(abs(x-tc['lon'][a]),abs(y-tc['lat'][b]))<=1/480
 print('GEBCO TID',int(tc['z'][b,a]),'1 km',[(int(k),int(v))for k,v in zip(*np.unique(tc['z'][dst<=1000],return_counts=True))])
