import csv
rows=list(csv.DictReader(open('fueltest.csv')))
assert len(set((r['km'],r['wind'],r['step']) for r in rows))==len(rows)==68
assert all(float(r['mach'])<.84 and float(r['kcas'])<300 and float(r['outside_min'])==0 for r in rows)
for w in ['R1','R2']:
 a=[r for r in rows if r['wind']==w and float(r['step'])==2]
 assert [int(i['km']) for i in a]==list(range(-40,41,5))
 for k in ['local','smooth']:
  v=[float(i[k])for i in a]
  print(w,k,v[0],v[-1],sum(q<p for p,q in zip(v,v[1:])))
  assert 210<v[0]-v[-1]<320
