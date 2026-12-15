import csv
rows=list(csv.DictReader(open('totals.csv')))
v={(r['family'],r['wind'],r['km'],r['mode'],float(r['step'])):r for r in rows}
assert len(rows)==len(v)==204
for col in ['local','smooth']:
 diffs=[];ground=[];steps=[]
 for (f,w,k,m,s),r in v.items():
  if m!='air' or s!=2.:continue
  value=float(r[col])
  if f=='light':
   diffs.append(value-float(v['prior',w,k,m,s][col]))
   assert float(r[col+'_margin'])<0
  steps.append(abs(value-float(v[f,w,k,'air',10.][col])))
  ground.append(abs(value-float(v[f,w,k,'ground',2.][col])))
 print(col,'paired',min(diffs),max(diffs),'step',max(steps),'ground',max(ground))
 assert min(diffs)>0 and max(steps)<2 and max(ground)<5
assert min(float(i['min_force'])for i in rows)>.5
