from pathlib import Path
import csv,hashlib
base=Path('../../clocklink/src')
for f in ('radio.csv','measurements.csv','run.py','doppler.py'):
 p=base/f; print(f,hashlib.sha256(p.read_bytes()).hexdigest())
 Path(f).write_bytes(p.read_bytes())
with open(base/'cases.csv') as f:
 r=csv.DictReader(f)
 with open('cases.csv','w') as g:
  out=csv.DictWriter(g,r.fieldnames,lineterminator='\n');out.writeheader()
  out.writerows(x for x in r if x['climb']=='0' and x['rate'] and float(x['rate'])<=1.5)
