import csv
from pathlib import Path
assert Path('duct.py').is_file()
from duct import channel
def read(f):return list(csv.DictReader(open(f+'.csv')))
def check(f,n):
 a=read(f)
 assert len(a)==n
 for x,y in zip(a[::2],a[1::2]):
  assert (x['engine'],y['engine'])==('air','ground')
  assert x['case']==y['case'] and x['product']==y['product'] and x['passes']==y['passes']
  for key,tol in [('dt',.001),('miss_m',.2),('casmax',.01),('bfo8',.01)]:
   assert abs(float(x[key])-float(y[key]))<tol
check('polar',24);check('extended',20);check('sweep',8)
a=read('result')
assert len(read('times'))==880 and len(a)==22
assert all(int(x['fit_both'])==int(x['product']=='R1' and x['mode'].endswith('free')) for x in a)
assert len([x for x in a if int(x['fit_both'])])==3
for x in a:
 if x['mode'].endswith('free'):
  assert int(x['matches'])==20 and x['flight_pass']=='1'
  assert float(x['miss_m'])<.5 if x['product']=='R1' else 220<float(x['miss_m'])<225
 if x['mode']=='solve':assert x['flight_pass']=='0'
assert all(float(x['miss_m'])>40 for x in read('sweep'))
print('All event and sensitivity regressions passed')
