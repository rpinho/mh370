import csv,numpy as np
def read(f):return list(csv.DictReader(open(f+'.csv')))
paths=read('paths')
for line in read('summary'):
 group=[v for v in paths if all(v[k]==line[k]for k in ('step_hours','days'))and(line['sites']=='all'or float(v['south'])in [34.5,35,35.5,37,37.5,38])]
 assert len(group)==(31 if line['sites']=='all'else 6)
 a,b=[np.array([float(v[k])for v in group])for k in ('normalize_mean_km','mean_normalized_km')]
 assert int(line['base6h_n_closer'])==sum(b<a)
 for x,k in [(a,'base6h_normalize_mean_km'),(b,'base6h_mean_normalized_km')]:
  assert abs(np.median(x)-float(line[k]))<=.00501
 print(line['step_hours'],line['days'],line['sites'],sum(b<a),len(a))
