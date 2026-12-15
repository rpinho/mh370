from challenge import *
import shutil,zipfile
out=home/'deliver';study=out/'flat_search'
def copy(src,base=study):
 src=Path(src);p=base/src.name;p.parent.mkdir(exist_ok=True,parents=True);shutil.copy2(src,p)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
for ext in ['*.py','*.csv','historical.json','PLAN.md','lock.txt','*.png','*.npz']:
 for src in home.glob(ext):
  if src.name not in ['pack.py','summaryview.py','overview.png']:copy(src)
with (study/'previous.txt').open('w') as f:csv.writer(f).writerows(references())
(study/'expected.json').write_text(json.dumps({p.name:sha(p) for p in sorted(home.glob('*.csv'))},indent=2))
for item in ('archive','restart','download','tags','raster','index'):
 copy(root/'north'/(item+'.py'),out/'north')
for i in range(4):copy(root/'fields'/'deliver'/'north'/f'{i}.tif',out/'north')
copy(root/'timing'/'timing.py',out/'timing')
copy(root/'contacts'/'p2.geojson',out/'contacts')
copy(root/'records'/'fetch.py',out/'records')
def blocks(i,x,y,d):
 r=raster(i);j,k=r.xy(x,y)
 for u in range((j-d)//512,(j+d)//512+1):
  for v in range((k-d)//512,(k+d)//512+1):
   yield tile(i,u+v*r.cols)
for n in controls():
 for p in blocks(1,*sites()[n],256):
  copy(root/'fields'/p,out/'fields'/'tiles')
picks={tile(1,int(row['block'])) for row in read('fields')}
for level in (5,4):
 for row in read('challenge'+str(level)):
  for i in (0,2):picks.update(blocks(i,float(row['lon']),float(row['lat']),250))
for f in picks:
 if f.exists():copy(f,study/'tiles')
if Path('REPORT.md').exists():copy('REPORT.md',out)
paths=sorted(x for x in out.rglob('*') if x.is_file() and x.name!='SHA256SUMS' and not {'mpl','__pycache__','parts'}.intersection(x.parts))
(out/'SHA256SUMS').write_text(''.join(sha(x)+'  '+str(x.relative_to(out))+'\n' for x in paths))
with zipfile.ZipFile('MH370-flat-search.zip','w',compression=zipfile.ZIP_DEFLATED) as archive:
 for p in paths+[out/'SHA256SUMS']:archive.write(p,p.relative_to(out))
