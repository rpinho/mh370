import csv
from collections import Counter
r=list(csv.DictReader(open('results.csv')))
assert len(r)==len(set((x['site'],x['cal'],x['mode'])for x in r))==102
for m in ['timings','joint']:
 a=[x for x in r if x['mode']==m]
 print(m,Counter((x['coarse'],x['fine'])for x in a),sum(int(x['passed'])for x in a),sum(int(x['strict'])for x in a))
 for k in ['check_m','closure_m','tmax','fmax','f1839','f2314','call_peak','turn_change','speed_change']:
  vals=[float(x[k])for x in a]
  print(k,min(vals),max(vals))
 print([(x['site'],x['cal']) for x in a if x['passed']=='0'][:22])
assert sum(int(x['passed'])for x in r if x['mode']=='timings')==36
assert sum(int(x['passed'])for x in r if x['mode']=='joint')==46
assert all(x['fine']=='0' and x['coarse']=='0' and float(x['check_m'])<.1 and int(x['strict'])==0 for x in r)
assert all(float(x['tmax'])<=29 for x in r if x['mode']=='timings')
