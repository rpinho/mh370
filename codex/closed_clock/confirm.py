from combine import *
rows=read('result')
assert len(rows)==16 and all(int(x['flight_pass'])==1 and int(x['jump'])==0 for x in rows)
assert sum(int(x['fit_both']) for x in rows)==2
for label in ['501.0','504.37','later']:
 a=[r for r in rows if r['schedule']==label or (label=='later' and float(r['schedule'])>580)]
 assert len(a)==(4 if label=='later' else 6)
 print(label,sum(int(r['matches']) for r in a),len(a)*20)
 for key in ['ocean','off_direction','miss_m','max_difference']:
  vs=[float(r[key]) for r in a];print(key,min(vs),max(vs))
for x in rows:
 assert not (int(x['fit_both']) and int(x['matches'])>0)
 if x['schedule']=='501.0':assert int(x['matches'])==16 and abs(float(x['ocean']))<1
assert len(read('times'))==640
