import numpy as np,csv
d=np.load('apr.npz');e=np.load('early.npz');s=np.load('data.npz')
assert len(d['x'])==202 and len(e['x'])==203
assert (d['q']==0).all() and np.max(np.abs(d['errors']))<3e-5
assert np.max(np.abs(e['errors']))<3e-5
assert ((e['q']==0).all((1,2))&(e['h']<2)).sum()==40
assert (s['idx']==np.arange(202)).all()
r=list(csv.DictReader(open('scores.csv')))
for k,n in [('raw',2),('C2',0),('row3to5',6),('row3to15',6),('pedMedian',0),('pedMean',0)]:
 a=[p for p in r if p['method']==k]
 assert len(a)==356 and a[0]['id']=='18719' and float(a[0]['leftExcess'])<0 and float(a[0]['rightExcess'])<0
 assert sum(float(v['meanFlankScaled'])<=float(a[0]['meanFlankScaled']) for v in a[1:])==n
print('native March and later holdout sizes, flags and reference scores verified')
