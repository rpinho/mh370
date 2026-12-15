from pathlib import Path
import json,shutil,zipfile,hashlib
src=Path('analysis')
out=Path('deliver')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
expect={str(p.relative_to(src)):sha(p) for p in sorted([*src.glob('*.csv'),*src.glob('data/*')])}
(src/'expected.json').write_text(json.dumps(expect,indent=2))
for p in src.rglob('*'):
 if p.is_file() and (p.suffix in ['.py','.csv','.png','.json'] or 'data' in p.parts) and 'mpl' not in p.parts:
  d=out/p;d.parent.mkdir(exist_ok=True,parents=True);shutil.copy(p,d)
if Path('REPORT.md').exists():shutil.copy('REPORT.md',out)
(out/'SHA256SUMS').write_text(''.join(f'{sha(p)}  {p.relative_to(out)}\n' for p in sorted(out.rglob('*')) if p.is_file() and p.name!='SHA256SUMS'))
with zipfile.ZipFile('MH370-review2022.zip','w',zipfile.ZIP_DEFLATED) as z:
 for p in sorted(out.rglob('*')):
  if p.is_file():z.write(p,p.relative_to(out))
