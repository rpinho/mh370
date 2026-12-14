import csv,lzma
from collections import Counter
rows=[]
for f in ['drift/march.csv','drift_holdout/gdp.csv','drift_holdout/year.csv','drift_holdout/hourlyregion.csv','driftwide/src/wide.csv.xz']:
 stream=lzma.open('../../'+f,'rt')if f.endswith('xz')else open('../../'+f)
 seen={r['ID']for r in csv.DictReader(stream)if r['ID']}
 rows.extend((q,f)for q in sorted(seen))
with open('extra.csv','w')as f:
 w=csv.writer(f);w.writerow(['ID','file']);w.writerows(rows)
