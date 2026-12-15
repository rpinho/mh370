from reproduce import *
import shutil,zipfile
out=work/'deliver';study=out/'south_maps'
def copy(src,dest=study):
 src=Path(src);dest.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dest/src.name)
for ext in ('*.py','*.png','*.npz','*.csv','area_excerpt.geojson'):
 for src in work.glob(ext):
  if src.name!='pack.py':copy(src)
for name in ['tags','archive','index','raster','over','restart','download']:
 copy(root/'north'/f'{name}.py',out/'north')
for i in range(4):copy(root/'fields'/'deliver'/'north'/f'{i}.tif',out/'north')
copy(root/'records'/'fetch.py',out/'records')
if Path('REPORT.md').exists():copy('REPORT.md',out)
(study/'input.json').write_text(json.dumps({k:digest(root/k) for k in sources()},indent=2))
(study/'expected.json').write_text(json.dumps({p.name:digest(p) for p in sorted(work.glob('*.csv'))},indent=2))
files=sorted(p for p in out.rglob('*') if p.is_file() and not {'parts','__pycache__','mpl'}.intersection(p.parts) and p.name!='SHA256SUMS')
(out/'SHA256SUMS').write_text(''.join(digest(p)+'  '+str(p.relative_to(out))+'\n' for p in files))
with zipfile.ZipFile('MH370-south-maps.zip','w',compression=zipfile.ZIP_DEFLATED) as archive:
 for p in files+[out/'SHA256SUMS']:archive.write(p,p.relative_to(out))
