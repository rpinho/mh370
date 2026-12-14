import csv
from collections import Counter
r=list(csv.DictReader(open('fits.csv')))
assert len(r)==len(set((q['site'],q['wind'],q['extra'])for q in r))==102
for delay in ['0','120']:
 a=[q for q in r if q['extra']==delay]
 print(delay,Counter((q['status'],q['joined'],q['pass_t'],q['pass_f'])for q in a))
 for k in ['tmax','turn','c0','c1','k0','k1','fmax','f1941','f2315','check_arrival','check_light']:
  y=[float(q[k]) for q in a];print(k,round(min(y),5),round(max(y),5))
assert all(q['status']=='0'and q['joined']=='1'and q['pass_t']=='0'and q['pass_f']=='1'for q in r)
assert all(48<float(q['tmax'])<61 and float(q['check_arrival'])<.02 for q in r)
