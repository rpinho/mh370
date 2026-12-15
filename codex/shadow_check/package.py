from pathlib import Path
import shutil,hashlib,json,zipfile
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
src=Path('analysis')
expected={str(p.relative_to(src)):sha(p) for p in sorted([*src.glob('*.csv'),*src.glob('data/*')])}
(src/'expected.json').write_text(json.dumps(expected,indent=2))
out=Path('deliver');dst=out/'analysis';dst.mkdir(exist_ok=True,parents=True)
for p in src.rglob('*'):
 if not p.is_file() or 'mpl' in p.parts or '__pycache__' in p.parts:continue
 q=dst/p.relative_to(src);q.parent.mkdir(exist_ok=True,parents=True);shutil.copy(p,q)
for p in ['REPORT.md','extract.py','collect.py']:
 if Path(p).exists():shutil.copy(p,out/p)
(out/'SHA256SUMS').write_text(''.join(f'{sha(p)}  {p.relative_to(out)}\n' for p in sorted(out.rglob('*')) if p.is_file() and p.name!='SHA256SUMS'))
with zipfile.ZipFile('MH370-shadow-check.zip','w',compression=zipfile.ZIP_DEFLATED) as z:
 for p in sorted(out.rglob('*')):
  if p.is_file():z.write(p,p.relative_to(out))
