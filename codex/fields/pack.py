from fetch import *
import shutil,zipfile,tags
out=home/'deliver';out.mkdir(exist_ok=True)
for folder in ['analysis','contacts','north','timing','records']:(out/folder).mkdir(exist_ok=True)
dest=out/'analysis'
def dig(k):return hashlib.sha256(Path(k).read_bytes()).hexdigest()
sources=['../north/areas.geojson','../contacts/p2.geojson','../records/grid.tif']+[f'../seabed/{k}.geojson' for k in ('dt','ph','dh')]+[f'../mh370/{k}_coverage.geojson' for k in ('atsb','oi')]
(dest/'sources.json').write_text(json.dumps({k:dig(k) for k in sources},indent=2))
(dest/'expected.json').write_text(json.dumps({k.name:dig(k) for k in sorted(home.glob('*.csv'))},indent=2))
for ext in ('*.csv','*.py','*.npz','*.png','PLAN.md'):
 for file in home.glob(ext):
  if file.name!='pack.py':shutil.copy2(file,dest/file.name)
for source in ['../contacts/p2.geojson','../timing/timing.py','../records/fetch.py']:
 shutil.copy2(source,out/source[3:])
shutil.copy2('../seabed/survey.py',dest/'survey.py')
for name in ('archive','download','over','index','tags','raster','restart'):
 shutil.copy2(north/(name+'.py'),out/'north'/(name+'.py'))
for i in range(4):
 os.chdir(north)
 data=Path(f'{i}.tif').read_bytes();ps=list(tags.pages(i))
 size=max(int(a.ctypes.data-np.frombuffer(a.base,dtype='u1').ctypes.data+a.nbytes) for p in ps for a in p.values())+64
 (out/'north'/f'{i}.tif').write_bytes(data[:size]);os.chdir(home)
shutil.copytree('tiles',dest/'tiles',dirs_exist_ok=True)
if Path('REPORT.md').exists():shutil.copy2('REPORT.md',out/'REPORT.md')
paths=sorted(x for x in out.rglob('*') if x.is_file() and x.name!='SHA256SUMS' and not {'mpl','__pycache__','parts'}.intersection(x.parts))
(out/'SHA256SUMS').write_text(''.join(dig(x)+'  '+str(x.relative_to(out))+'\n' for x in paths))
with zipfile.ZipFile('MH370-fields.zip','w',compression=zipfile.ZIP_DEFLATED) as archive:
 for p in paths+[out/'SHA256SUMS']:archive.write(p,p.relative_to(out))
