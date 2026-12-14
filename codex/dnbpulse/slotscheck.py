from pathlib import Path
import csv,hashlib,json
rows=list(csv.DictReader(open('slots.csv')))
selected={k for k,url in json.load(open('more.json'))}
assert selected=={k for k,n,t in json.load(open('screen.json')) if n>0}
for row in rows:
 for key in ('radiance','geo'):
  p=Path('../../dnbblind/raw')/row[key]
  with p.open('rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()==row[key+'_sha']
print('verified all calibrated slot file pairs',len(rows))
