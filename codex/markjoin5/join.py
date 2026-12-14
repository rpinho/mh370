import csv, json, io, sys, subprocess, math
from pathlib import Path
import shapely as s
from shapely.geometry import shape,Point
from pyproj import Transformer,Geod
import numpy as np
root=Path('../../markouterprior/src')
g=Geod(ellps='WGS84')
def classify(distance):
 return np.select([distance>121,distance< -121,abs(distance)<119],['full','outside','partial'],'border')
def signed(poly,p):
 return s.distance(s.boundary(poly),p)*np.where(s.covers(poly,p),1.,-1.)
def controls():
 rng=np.random.default_rng(211002)
 n=4096
 x=rng.uniform(-1e6,1e6,n);y=rng.uniform(-1e6,1e6,n)
 p=s.points(x,y)
 r=rng.uniform(125,450,n)
 boxes=s.box(x-r,y-r,x+r,y+r)
 assert (classify(signed(boxes,p))=='full').all()
 assert (classify(signed(boxes,s.points(x+r+rng.uniform(-115,115,n),y)))=='partial').all()
 assert (classify(signed(boxes,s.points(x+r+125,y)))=='outside').all()
 assert (classify(signed(boxes,s.points(x+r+120,y)))=='border').all()
 assert (classify(signed(boxes,np.roll(p,11)))=='outside').all()
 assert (classify(signed(s.difference(boxes,s.buffer(p,40)),p))=='partial').all()
 print('full, crossing, far, threshold, shifted, hole tests:',n,'each')
controls()
rows=[]
for rule in ['primary','dhj0valid']:
 for a in csv.DictReader(open('../../markwide/src/'+rule+'_enclosed_refined.csv')):
  if a['has_disk']=='yes' and a['inside_gp']=='0' and (rule=='primary' or a['component']=='1005'):
   rows.append((a['component'],float(a['test_lon']),float(a['test_lat'])))
assert set(z[0] for z in rows)=={'1005','1119','1120','1136','1302'} and len(rows)==5
anchors=list(csv.DictReader(open(root/'anchors.csv')))
features=[json.loads(z)for z in open(root/'outer.geojsonl')]
polys=np.array([shape(z['geometry'])for z in features])
ids=[z['properties']['id']for z in features]
assert s.is_valid(polys).all() and len(set(ids))==len(ids)
print(len(ids),'clipped polygons,',len(anchors),'anchors')
pairs='lon,lat\n'+''.join(f'{x},{y}\n' for _,x,y in rows)
old=subprocess.check_output([sys.executable,'-B','lookup.py'],cwd=root,input=pairs,text=True)
with open('second.csv','w')as f:f.write(old)
other=list(csv.DictReader(io.StringIO(old)))
assert len(other)==5
with open('near.csv','w') as f, open('disk.csv','w')as h:
 near=csv.writer(f);disk=csv.writer(h)
 near.writerow(['id','type','key','name','meters','n_within_2km'])
 disk.writerow(['id','feature','class','signed_m','coarse_delta_m'])
 for (key,x,y),ref in zip(rows,other):
  assert int(ref['in_outer'])==1
  p=Point(x,y)
  # Exhaustive containment, no index.
  covers=sorted(ids[i]for i in np.where(s.covers(polys,p))[0])
  assert '|'.join(covers)==ref['covers']
  # Near-feature enumeration by bbox larger than the disk in both axes.
  xx,yy,X,Y=s.bounds(polys).T
  ix=np.where((xx<x+.003)&(X>x-.003)&(yy<y+.003)&(Y>y-.003))[0]
  tr=Transformer.from_crs('EPSG:4326',f'+proj=aeqd +ellps=WGS84 +lon_0={x} +lat_0={y}',always_xy=True)
  def project(obj):return s.transform(obj,tr.transform,interleaved=False)
  for kind in ['all']+sorted(set(a['type']for a in anchors)):
   group=[a for a in anchors if kind=='all' or a['type']==kind]
   ds=sorted((project(Point(float(a['lon']),float(a['lat']))).distance(Point(0,0)),a['key'],a['tag']) for a in group)
   d,i,tag=ds[0]
   if kind=='all':
    assert abs(d-float(ref['nearest_m']))<.006 and i==ref['nearest_key']
    assert set(j for r,j,_ in ds if r<=2000)==set(filter(None,ref['keys_2km'].split('|')))
    print(key,round(d,2),tag,covers)
    if key=='1302':assert d<5 and 'sss_deeptow-4051.27157' in covers
   near.writerow([key,kind,i,tag,round(d,3),sum(r<=2000 for r,_,_ in ds)])
  count=0
  for i in ix:
   def value(step):return float(signed(project(s.segmentize(polys[i],step)),Point(0,0)))
   m=value(.0002)
   if m< -121:continue
   m2=value(.00005)
   assert abs(m2-m)<.01 and ((m2>=0)==(ids[i]in covers))
   disk.writerow([key,ids[i],classify(m2),round(m2,4),round(m2-m,6)])
   count+=1
  if not count:disk.writerow([key,'','no overlap','',''])
# Exploratory crosscheck using model points, coarse boxes and ring labels excluded from anchors
pts=[r for r in csv.DictReader(open(root/'points.csv')) if r['region']=='outer']
context=list(csv.DictReader(open(root/'context.csv')))
with open('context_check.csv','w')as f:
 tab=csv.writer(f)
 tab.writerow(['id','kind','nearest_key','distance_m','box_membership'])
 for key,x,y in rows:
  boxes='|'.join(z['source']+'-'+z['row'] for z in context if float(z['xmin'])<=x<=float(z['xmax']) and float(z['ymin'])<=y<=float(z['ymax']))
  for kind in sorted(set(z['source']for z in pts)):
   d,k=min((g.inv(x,y,float(z['lon']),float(z['lat']))[2],z['key']) for z in pts if z['source']==kind)
   tab.writerow([key,kind,k,round(d,3),boxes])
