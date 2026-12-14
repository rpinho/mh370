from pathlib import Path
import xml.etree.ElementTree as ET,json
import numpy as np, shapely as s, pyproj,csv
base=Path('<local>/agy_swarm_1213')
src=base/'mh370_joint_target_pinpoint/data/raw'
trace=Path('../../marknewcoverage/src/oi-2018-coverage-traced.geojson')
doc=src/'armada/doc.kml'
assert doc.read_bytes()==Path('../../markgrid/src/raw/doc.kml').read_bytes()
ns='{http://www.opengis.net/kml/2.2}'
T=pyproj.Transformer.from_crs(4326,'+proj=laea +lat_0=-31 +lon_0=96 +ellps=WGS84 +units=m',always_xy=True)
geod=pyproj.Geod(ellps='WGS84')
def read(prefix):
 pm,=[p for p in ET.parse(doc).iter(ns+'Placemark')if str(p.findtext(ns+'name')).startswith(prefix)]
 xy=np.array([[float(v)for v in q.split(',')[:2]]for q in pm.findtext('.//'+ns+'coordinates').split()])
 return xy
def metric(p):return s.transform(s.segmentize(p,.005),T.transform,interleaved=False)
def write(f,header,z):
 with open(f+'.csv','w') as h:
  w=csv.writer(h,lineterminator='\n');w.writerow(header.split());w.writerows(z)
pts=read('Ocean Infinity 2018');oldpts=read('Australia/China')
box=s.Polygon(pts);early=s.make_valid(s.Polygon(oldpts),method='linework')
early=s.union_all([k for k in s.get_parts(early) if k.geom_type in ['Polygon','MultiPolygon']])
features=json.loads(trace.read_text())['features']
strip=s.union_all([s.geometry.shape(t['geometry'])for t in features if t['properties']['kind']=='covered'])
kml,old,progress=[metric(p) for p in (box,early,strip)]
assert all(q.is_valid and q.area>0 for q in (kml,old,progress))
def area(q):return q.area/1e6
def check():
 for lab,p,h in [('new',box,pts),('old',early,oldpts),('progress',strip,None)]:
  if h is not None:print(lab,'vertices & closure km',len(h),geod.inv(*h[0],*h[-1])[2]/1e3,s.is_valid_reason(s.Polygon(h)))
  q=s.orient_polygons(s.segmentize(p,.005))
  a=area(metric(q));b=geod.geometry_area_perimeter(q)[0]/1e6
  print(lab,a,b)
  assert abs(a-b)<.1
 cases={'fill':kml,'fill_minus_previous':kml-old,'previous':old,'covered':progress,'new_inside_old':kml&old,'new_or_previous':progress|old,'extra_fill':kml-progress,'strip_outside_fill':progress-kml}
 rows=[]
 for label,p in cases.items():
  rows.append([label,area(p),area(p&progress),area(p&old),area(p&progress)/area(p|progress),area(p-progress),area(progress-p)])
 write('areas','region area_km2 trace_overlap prior_overlap jaccard extra missing',rows)
 for row in rows:print(row[0],np.round(row[1:],3))
 # Linework even-odd validation with original ray casting.
 import sys
 sys.path.insert(0,str(base/'mh370_joint_target_pinpoint/src'))
 from mh370_pinpoint.geometry import points_in_polygon
 rng=np.random.default_rng(261214)
 x,y=rng.uniform([89,-39],[103,-25],(20000,2)).T
 for p,h in [(box,pts),(early,oldpts)]:
  v=points_in_polygon(x,y,np.vstack([h,h[0]]))
  u=s.contains_xy(p,x,y)
  print('native ray hits, discrepancies',v.sum(),np.count_nonzero(u!=v))
  assert np.array_equal(v,u)
 # Repeat sampled overlap on a regular equal-area grid shifted by fixed integer km.
 X,Y=np.meshgrid(np.arange(-800,800)*1000.,np.arange(-1000,1000)*1000.)
 from scipy.signal import fftconvolve
 def shape(p):
  s.prepare(p)
  return s.contains_xy(p,X,Y).astype(np.float32)
 a=shape(progress)
 rad=rng.uniform(25,220,8192)*1000
 angle=rng.uniform(-np.pi,np.pi,len(rad));dx=np.rint(rad*np.sin(angle)/1000).astype(int);dy=np.rint(rad*np.cos(angle)/1000).astype(int)
 for tag,p in [('fill',kml),('cut',kml-old)]:
  b=shape(p)
  assert abs(b.sum()-area(p))<300 and abs(a.sum()-area(progress))<300
  overlap=np.rint(fftconvolve(a,b[::-1,::-1],mode='full'))
  j=overlap/(a.sum()+b.sum()-overlap)
  ref=j[1999,1599];sh=j[1999+dy,1599+dx]
  print('grid overlap',tag,ref,'shift median and max',np.median(sh),sh.max(),'ge',sum(sh>=ref))
  assert abs(ref-area(p&progress)/area(p|progress))<.002
if __name__=='__main__':check()
