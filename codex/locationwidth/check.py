import csv
def rows(k):return list(csv.DictReader(open(k+'.csv')))
f=[r for r in rows('fixed')if r['skip']=='1']
assert len(f)==len(set(r['target']for r in f))==18
assert {r['target'] for r in f if float(r['score'])>1}=={'11518','12062','A'}
v=[r for r in rows('spokes')if r['skip']=='1']
for az in (48,138,228,318):
 data=[r for r in v if int(r['az'])==az]
 good=41 if az in (48,228)else 3
 assert len(data)==41
 assert [int(q['km'])for q in data if float(q['score'])<=1]==list(range(good))
 print(az,good,max(float(q['score'])for q in data[:good]))
