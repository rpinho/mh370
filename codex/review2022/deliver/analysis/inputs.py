"""Build small derived extracts, using local public files."""
import json,os,csv,hashlib
from pathlib import Path
import shapely as sh
import numpy as np
import pyproj
from figure import save
root=Path.cwd().parent.parent
prov={}
def read(p):
 f=root/p;prov[p]=hashlib.sha256(f.read_bytes()).hexdigest()
 if p.endswith('json'):return json.loads(f.read_text())['features']
 return list(csv.DictReader(open(f)))
roi=sh.box(94.35,-33.96,96.25,-32.4)
layers={}
def layer(name,features):
 a=sh.union_all([sh.geometry.shape(f['geometry']).buffer(0) for f in features]).intersection(roi)
 layers[name]=sh.geometry.mapping(a)
a=read('north/areas.geojson')
for name,i in [('early',0),('gap',1),('strip',5),('review',28)]:layer(name,[a[i]])
layer('oi18',a[6:11])
for name in ['dt','ph','dh']:layer('wfs_'+name,read('seabed/'+name+'.geojson'))
layer('model_early',read('mh370/atsb_coverage.geojson'))
layer('model_oi18',[f for f in read('mh370/oi_coverage.geojson') if f['properties']['layer']=='oi2018'])
layer('model_core',[f for f in read('mh370/posterior_runs.geojson') if f['properties']['layer']=='core'])
Path('data/maps.json').write_text(json.dumps(layers,separators=(',',':')))
targets=[]
def add(group,key,x,y,weight=''):
 targets.append(dict(group=group,id=key,lon=x,lat=y,weight=weight))
for f in read('contacts/p2.geojson'):
 add('contacts',f['properties']['CONTACT_RE'].split('_')[0],*f['geometry']['coordinates'])
for j,r in enumerate(read('mh370/audit.csv')):
 if int(r['runs_of_16'])>=12:add('core',j,r['lon'],r['lat'],r['runs_of_16'])
for file in ['records/sites','seabed/global','seabed/global_wfs','fields/sweep','flat_search/challenge5','flat_search/challenge4']:
 for j,r in enumerate(read(file+'.csv')):
  add(file.split('/')[1],r.get('site',j+1),r['lon'],r['lat'])
for r in read('weatherflight/southern_starts.csv'):
 for phase in ['first','landing']:add(phase,r['name'],r[phase+'_lon'],r[phase+'_lat'])
save('data/points',targets)
Path('data/origins.json').write_text(json.dumps(prov,indent=2))
