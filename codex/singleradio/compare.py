import csv
def read(x):return list(csv.DictReader(open(x+'.csv')))
q=read('joint')+read('braked')
a={row['id']:row for row in q}
tests=read('tests')
assert len(q)==len(a)==320 and len(tests)==1920
assert set(a)=={row['id'] for row in tests}
for k in ['nominal','other']:
 group=[r for r in tests if int(r[k])]
 for j in (7,14,19):
  passed=[r for r in group if int(a[r['id']]['pass'+str(j)])]
  print(k,'radio',j,len(passed),'of',len(group),'distinct states',len({t['id'] for t in passed}),'durations',sorted({int(t['sec']) for t in passed}))
  if not passed:continue
  print('minimum deduction',min(float(r[key]) for r in passed for key in ('d0','d1')))
  for cap in (150,250,350,500):
   pool=[r for r in passed if any(0<=float(r[key])<=cap for key in ['d0','d1'])]
   print('cap',cap,len(pool),sorted({r['id']for r in pool})[:4])
   if cap==150:assert not pool
