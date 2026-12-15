from pathlib import Path
import hashlib,shutil,zipfile
files=[Path('REPORT.md')]+sorted(p for p in Path('analysis').glob('*') if p.suffix in ('.py','.md','.json','.txt','.csv','.png'))+sorted(p for p in Path('analysis/data').glob('*') if p.is_file())
d=Path('deliver');d.mkdir(exist_ok=True)
for p in files:
 (d/p).parent.mkdir(exist_ok=True,parents=True)
 shutil.copyfile(p,d/p)
ledger=Path('SHA256SUMS')
(d/ledger).write_text(''.join(hashlib.sha256((d/p).read_bytes()).hexdigest()+'  '+str(p)+'\n' for p in files))
with zipfile.ZipFile('MH370-blind-strip.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for p in files+[ledger]:z.write(d/p,p)
