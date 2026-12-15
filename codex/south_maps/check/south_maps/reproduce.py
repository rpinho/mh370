"""Offline checks from included native data. Explicit flags for source refresh."""
from points import *
import adjacent,sample,verifyholes,dense,tables,masks,holes,later,survey,fusion
import subprocess
def digest(path):
 return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def sources():
 pin='56af9a46c34eb6349385c6e5fbec6ea43a856124';sha='3e88c149b2a5e3a6bc64f89bc598e380b1e4585f'
 links={'north/areas.geojson':'https://mh370map.com/data/search_areas.geojson','north/ais.json':'https://mh370map.com/api/live','seabed/dt.geojson':survey.url('dt')}
 for k,count in [('sc',4),('phase',3)]:
  for i in range(1,count+1):links[f'north/{k}{i}.js']=f'https://raw.githubusercontent.com/trise5631/trise5631.github.io/{sha}/{k}{i}.js'
 for k in ['atsb_coverage','oi_coverage']:links[f'mh370/{k}.geojson']=f'https://raw.githubusercontent.com/arniXIII/mh370/{pin}/out/{k}.geojson'
 return links
def refresh():
 hashes=json.load(open('input.json'))
 for path,url in sources().items():
  p=root/path
  if not p.exists():
   p.parent.mkdir(exist_ok=True)
   subprocess.run(['curl','-fsSL',url,'-o',str(p)],check=True)
  if path=='north/ais.json' and digest(p)!=hashes[path]:
   print('Live vessel feed changed. Retaining December summary observations.');continue
  assert digest(p)==hashes[path],path
  if path=='north/ais.json':later.december()
 masks.main();masks.tracks();holes.holes()
def reproduce():
 if '--archive' in sys.argv:
  dense.run();adjacent.run();verifyholes.run()
 if '--maps' in sys.argv:refresh()
 if '--terrain' in sys.argv:sample.bath()
 if '--overviews' in sys.argv:sample.overview()
 for path,log in [('native.npz','ranges'),('adjacent.npz','adj_ranges'),('hole_tiles.npz','hole_ranges')]:
  with np.load(path) as d:
   for a in tables.rows(log):assert hashlib.sha256(d[a['name']].tobytes()).hexdigest()==a['decoded']
 sample.analyze();fusion.main();tables.main();adjacent.test();verifyholes.test()
 p=tables.rows('pairs');q=tables.rows('native200')
 assert len(p)==10 and all(82.45<float(a['distance_km'])<82.46 for a in p)
 assert sum(int(a['positive']) for a in q)==99070 and all(a['count']==a['positive'] for a in q)
 assert all(a['impact_DT5km']=='1.0' for a in p)
 assert all(float(a['impact_insideDT_km'])>0 and float(a['burst_insideDT_km'])>0 for a in p)
 assert all(a['singleComponent']=='1' for a in tables.rows('hole_test'))
 for name,h in json.load(open('expected.json')).items():assert digest(name)==h,name
 print('Verified 25 native blocks, both positions in 10 model runs, terrain, distance witnesses and CSV digests.')
 if '--figures' in sys.argv:
  import figure
  figure.chart();figure.examples()
if __name__=='__main__':reproduce()
