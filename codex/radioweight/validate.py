import csv,sys
from pathlib import Path
r=list(csv.DictReader(open('cost.csv')))
assert len(r)==153 and max(float(a['worst'])for a in r)<7
s=list(csv.DictReader(open('summary.csv')))
assert len(s)==36
assert all(1.196<float(a['ratio'])<1.201 for a in s if a['family']=='timings' and a['score']=='seven')
if len(sys.argv)==2:
 b={(a['model'],a['wind'],a['km']):float(a['penalty'])for a in csv.DictReader(open(sys.argv[1])) if a['early']=='18:39:55.354'}
 assert len(b)==153
 d=max(abs(float(q['seven'])-b[q['family'],q['weather'],q['site']])for q in r)
 print('independent max cost discrepancy',d)
 assert d<.00001
