import numpy as np,csv
from src.grid import compute_ellipsoidal_row_areas_km2
a=np.load('band.npz');classes=a['classes']
w=np.broadcast_to(compute_ellipsoidal_row_areas_km2(a['lat'],.01)[:,None],classes.shape)
m=np.bincount(classes.ravel().astype(int),weights=w.ravel())[1:]
assert np.allclose(m,[136573.411,37955.360,492.398],atol=.002,rtol=0)
print('area',m,'missing percent',100*(m[1]+m[2])/m.sum(),100*m[2]/m.sum())
r={(x['case'],x['model']):x for x in csv.DictReader(open('residual.csv'))}
p={(x['case'],x['model'],x['rank']):x for x in csv.DictReader(open('pockets.csv'))}
for code in 'BC':
 for group in ['published','fill','overlap','wide']:
  v=r[group,code];best=p[group,code,'1']
  assert abs(sum(float(v[k])for k in ['missing_share','flat','moderate','steep'])-float(v['covered']))<1e-4
  assert abs(float(v['missing40'])-100*(m[2]+(m[1]if group in ['published','overlap']else 0))/m.sum())<1e-5
  print(code,group,v['post'],v['top1_retained_pct'],best['mass'],best['latitude'],best['longitude'])
