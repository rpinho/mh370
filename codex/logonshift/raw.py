import pymupdf, hashlib, csv
from pathlib import Path
p=Path('../../mh_reference/log.pdf')
assert hashlib.sha256(p.read_bytes()).hexdigest()=='f6450fa13ae0da776f5fa7ba225acd7daf6f311f136f0f7207c3d4efe4fb8f9b'
f=pymupdf.open(p);s='\n'.join(f[i].get_text()for i in [38,39])
for r in csv.DictReader(open('measurements.csv')):
 if r['width_us']:
  a=s.split('7/03/2014 '+r['clock']+'\n')[1].split('7/03/2014 ')[0]
  assert '\n'+r['freq_Hz']+'\n'+r['raw_us']+'\n' in a
  print(r['clock'],a.splitlines()[0],r['freq_Hz'],r['raw_us'])
