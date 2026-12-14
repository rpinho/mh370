import fitz,pyproj,rasterio,json,math,re,numpy as np
from pathlib import Path
from shapely.geometry import Point,MultiLineString,box
from shapely import transform
from audit import pages
from pyproj import Geod,Transformer
x0,y0=92.4070625,-35.8235625
g=Geod(ellps='WGS84')
def proj(to):return Transformer.from_crs(4326,to,always_xy=True)
ae=proj(f'+proj=aeqd +ellps=WGS84 +lat_0={y0} +lon_0={x0} +units=m')
web=proj(3857)
utm=proj(32746)
def inv(x,y):return utm.transform(x,y,direction='INVERSE')
def controls():
 r=np.random.default_rng(3421)
 az=r.uniform(-180,180,4096)
 for label,ds in [('near',r.uniform(0,119,4096)),('displaced',r.uniform(121,170000,4096))]:
  x,y,_=g.fwd(np.full_like(az,x0),np.full_like(az,y0),az,ds)
  a,b=inv(*utm.transform(x,y))
  err=abs(np.hypot(*ae.transform(a,b))-ds)
  assert max(err)<1e-5
  print(label,len(az),'max_error_m',round(max(err),8))
  if label=='displaced':
   assert (np.hypot(*ae.transform(b,a))>120).all()
def depth(f,x,y):
 a,b=web.transform(x,y)
 return round(float(next(f.sample([(a,b)],masked=True))[0]),1)
def actual():
 text=list(pages(Path('raw/u2.pdf'),'mu'))[1]
 pois=re.findall(r'Position\s*:\s*([\d.]+)E,\s*([\d.]+)N\s*Water Depth\s*:\s*([\d.]+)m',text)
 assert pois==[('503038.27','608.2066.66','4251'),('399289.58','6093679.66','4046.28')]
 with rasterio.open('raw/grid.tif') as f:
  print('target UTM46S',*(round(t,2) for t in utm.transform(x0,y0)),'GA Phase 1 elevation m',depth(f,x0,y0))
  # Transcribed from native Swire sheet, xref 205, page 32.
  pois.append(('589768.4','6166157.34','4225.87'))
  for e,n,d in pois:
   x,y=inv(float(e),float(n.replace('608.2066.66','6082066.66')))
   print('POI',round(x,6),round(y,6),'km',round(g.inv(x0,y0,x,y)[2]/1000,3),'reported depth m',d,'GA elevation m',depth(f,x,y))
   print('minimum absolute depth residual GA within 500m, 1km, 2km:')
   a,b=web.transform(x,y)
   i,j=f.index(a,b)
   I,J=np.mgrid[i-20:i+21,j-20:j+21]
   u,v=web.transform(*rasterio.transform.xy(f.transform,I.ravel(),J.ravel()),direction='INVERSE')
   dist=g.inv(np.full_like(u,x),np.full_like(v,y),u,v)[2]
   elev=f.read(1,window=rasterio.windows.Window(j-20,i-20,41,41)).ravel()
   print(*(round(float(np.abs(elev[dist<r]+float(d)).min()),1) for r in (500,1000,2000)))
 print('GA review center km',round(g.inv(x0,y0,95.3,-33.177)[2]/1000,3))
 js=json.load(open('raw/noaa.json'))
 assert js['spatialReference']['wkid']==4326 and not js.get('exceededTransferLimit')
 region=box(90,-38,95,-34)
 for row in js['features']:
  s=MultiLineString(row['geometry']['paths']).intersection(region)
  assert not s.is_empty
  d=transform(s.segmentize(.001),ae.transform,interleaved=False).distance(Point(0,0))
  print('regional archive year',int(row['attributes']['SURVEY_YEAR']),'nearest km',round(d/1000,3))
controls()
actual()
