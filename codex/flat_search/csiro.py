"""Separate post-selection illustration of the 35.6°S 92.8°E historical hypothesis, excluded from detection tests."""
from challenge import *
from datetime import datetime
import shapely as sh
x0,y0=92.8,-35.6
def build():
 rows={}
 for i,windows in [(0,[(307,9),(313,13),(323,6),(327,10)]),(1,[(1963,16),(1978,28),(2004,15),(2022,27)]),(2,[(4944292468,20000000)])]:
  r=raster(i)
  j,k=r.xy(x0,y0);d=1460
  xx=np.arange(j-d,j+d+1);yy=np.arange(k-d,k+d+1)
  lon=r.left+(xx+.5)*r.dx;lat=r.top-(yy+.5)*r.dy
  output=np.full((len(yy),len(xx)),-1,dtype=np.int16)
  for start,size in windows:
   if start<6000:start*=10**6;size*=10**6
   data=get(start,size);raw=recover(data) if i==1 else recover(recover(data));off,votes=identify(r,raw)
   for u in np.unique(xx//512):
    for v in np.unique(yy//512):
     b=u+v*r.cols;a,n=int(r.p[324][b])-off,int(r.p[325][b])
     if not(65536<a and a+n+4<len(raw)):continue
     assert struct.unpack_from('<I',raw,a-4)[0]==n and raw[a+n:a+n+4]==raw[a+n-4:a+n]
     block=np.frombuffer(zlib.decompress(raw[a:a+n]),dtype=r.dtype).reshape(512,512)
     iy,ix=yy//512==v,xx//512==u
     output[np.ix_(iy,ix)]=block[np.ix_(yy[iy]%512,xx[ix]%512)]
  rows.update({f'x{i}':lon,f'y{i}':lat,f'z{i}':output})
  print(i,np.mean(output>=0))
 np.savez_compressed('csiro.npz',**rows)
def inspect():
 rows=[]
 with np.load('csiro.npz') as d:
  for i in (0,1,2):
   x,y,z=d[f'x{i}'],d[f'y{i}'],d[f'z{i}']
   sx,sy=scale(x0,y0,raster(i));dist=np.hypot((x-x0)*sx,(y[:,None]-y0)*sy)
   decoded=z>=0;pos=(z>0)&(z<256)
   guarantee=min(abs(x-x0).max()*sx,abs(y-y0).max()*sy)
   if not decoded.all():guarantee=min(guarantee,dist[~decoded].min())
   if pos.any():
    idx=np.where(pos,dist,np.inf);a,b=np.unravel_index(np.argmin(idx),idx.shape)
    rg=geo.inv(x0,y0,x[b],y[a])[2];x1=x[b];y1=y[a]
   else:rg='';x1='';y1=''
   rows.append(dict(platform=['AUV','DT','DHJ'][i],decodedTo=round(guarantee),nearestPositive=round(rg,1) if rg else '',closestLon=x1,closestLat=y1,center=z[1460,1460],pixelsInside3km=pos[dist<3000].sum(),complete3km=decoded[dist<3000].all()))
 save('csiro',rows)
def history():
 proj=pyproj.Transformer.from_crs(4326,f'+proj=aeqd +lon_0={x0} +lat_0={y0} +datum=WGS84 +units=m',always_xy=True)
 p=sh.Point(0,0);rows=[]
 for group in ['sc','phase']:
  records=[]
  for i in range(1,5 if group=='sc' else 4):
   d=json.JSONDecoder().raw_decode((root/'north'/f'{group}{i}.js').read_text().split('(',1)[1])[0]['data']
   for ship,fix in d.items():
    for a,b in zip(fix,fix[1:]):
     if abs(x0-a[2])>3 or abs(y0-a[1])>3:continue
     t,v=(datetime.strptime(z[0],'%Y-%m-%d %H:%MZ') for z in (a,b))
     if (v-t).total_seconds()!=3600:continue
     line=sh.LineString([proj.transform(it[2],it[1]) for it in (a,b)])
     records.append([line.distance(p),line.length/1000,a[0],ship])
  for maxspeed in [50,8]:
   a,b,c,d=min(r for r in records if r[1]<maxspeed)
   rows.append(dict(source=group,cap=maxspeed,utc=c,km=round(a/1000,3),speed=round(b,3),label=d))
 fs=json.load(open(root/'north'/'areas.geojson'))['features']
 for idx in (0,6,25):
  g=sh.transform(sh.segmentize(sh.geometry.shape(fs[idx]['geometry']),.01),proj.transform,interleaved=False)
  rows.append(dict(source='MH370 Map',cap='',utc='',km=round(g.boundary.distance(p)*(-1 if g.covers(p) else 1)/1000,3),speed='',label=fs[idx]['properties']['name']))
 save('historical',rows)
if __name__=='__main__':
 if not Path('csiro.npz').exists():build()
 inspect()
 if (root/'north'/'sc1.js').exists():history()
