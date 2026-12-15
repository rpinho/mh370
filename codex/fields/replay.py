"""Run in analysis. Offline is default. --archive verifies stored ranges by decoding from GA again."""
from fetch import *
from fields import masks,counts
def execute(fn):
 subprocess.run([sys.executable,'-B',fn+'.py'],check=True)
def digest(path):
 return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def online():
 from survey import url as wfs
 commit='56af9a46c34eb6349385c6e5fbec6ea43a856124'
 sources={'../north/areas.geojson':'https://mh370map.com/data/search_areas.geojson'}
 for n in ['atsb_coverage','oi_coverage']:
  sources[f'../mh370/{n}.geojson']=f'https://raw.githubusercontent.com/arniXIII/mh370/{commit}/out/{n}.geojson'
 for n in ['dt','ph','dh']:sources[f'../seabed/{n}.geojson']=wfs(n)
 expected=json.load(open('sources.json'))
 for path,src in sources.items():
  p=Path(path);p.parent.mkdir(exist_ok=True)
  if not p.exists():subprocess.run(['curl','-fsSL','--retry','2','--max-time','120',src,'-o',path],check=True)
  if digest(path)!=expected[path]: print('Changed remote layer:',path)
 masks()
def archive_check():
 import fetch
 from revisit import selected
 for path in ['ranges.csv','extra_ranges.csv']:
  if path=='extra_ranges.csv':fetch.contacts=dict(selected())
  for row in csv.reader(open(path)):
   i,start,size=map(int,row[:3])
   check=scan(raster(i),start,size)
   assert list(map(str,check))==row,(check,row)
 fetch.contacts=contacts
def test():
 def data(name):return list(csv.DictReader(open(name+'.csv')))
 g=data('geometry');assert len(g)==12 and sum(int(t['within2km']) for t in g)==2
 assert {t['name'] for t in g if t['within2km']=='1'}=={'FD0146','FE0152'}
 sup=data('support');assert len([v for v in sup if v['primary']=='True'])==12
 assert all(float(t['support1000'])==0 and float(t['decoded1000'])==1 for t in sup if t['name']=='FE0194')
 assert sum(t['rank']=='1' for t in data('sweep'))==18
 assert sum(t['sensor']=='AUV' and t['paired15']!='' for t in data('validation'))==12
 assert [int(t['GE']) for t in data('flat') if t['radius']=='100' and t['cap']=='10']==[261,15,0]
 assert [int(t['within15']) for t in data('seams') if t['sector']=='both'][:2]==[2,6]
 assert all(float(v['max_score'])>4.7 for v in data('fd0078') if v['radius']=='300' and v['scale']=='0' and v['center']!='target')
 print('Passed numerical tests.')
if __name__=='__main__':
 if '--archive' in sys.argv:archive_check()
 if '--maps' in sys.argv:online()
 if '--test' not in sys.argv:
  counts()
  for f in ['figures','repeat','sweep','extras','validate','terrain','regional','flat','seams','fd0078']:execute(f)
 test()
 for name,h in json.load(open('expected.json')).items():
  if digest(name)!=h:raise AssertionError('Check numerical differences in '+name)
 print('Verified all CSV hashes.')
