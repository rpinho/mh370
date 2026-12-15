import csv
import numpy as np
rows=list(csv.DictReader(open('cost.csv')))
assert len(rows)==64
for key in ['dv','gap','verr','up']:
 print(key,max(float(r[key]) for r in rows))
for before in [360,240,120,0]:
 z=[r for r in rows if r['step']=='2'and r['before']==str(before)]
 assert len(z)==8
 for m in ['smooth','local']:
  v=np.array([[float(r[m+k])for k in ['94','97','','103']]for r in z])
  assert (np.diff(v,axis=1)<0).all()
  print(before,m,(v>=0).sum(axis=0))
  assert (v[:,2]<0).all()
print('per case discrepancy')
for r in rows:
 if r['step']=='2' and r['before']=='120':
  print(r['case'],r['turn'],float(r['smooth'])-float(r['local']))
from pathlib import Path
import os
early=list(csv.DictReader(open(Path(os.environ['MH_ROOT'])/'pressureearly'/'radio.csv')))
radio={(r['w']+'_'+r['kind'],r['sm']):abs(float(r['first'])) for r in early if r['mode']=='ray'}
z=[r for r in rows if r['step']=='2' and r['before']=='120']
for tol in (29,29.01):
 for suffix in ['','97','94']:
  passed=[r for r in z if radio[r['case'],r['turn']]<=tol and min(float(r[k+suffix]) for k in ['smooth','local'])>=0]
  print(tol,suffix,'both',len(passed))
  assert len(passed)==(4 if suffix=='94' and tol>29 else 0)
