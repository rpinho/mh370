import csv,collections
def rows(name):return list(csv.DictReader(open(name+'.csv')))
gp=[i for i in rows('tight') if i['source']=='gp4']
ov=rows('overlay')
assert len(gp)==18 and len(ov)==36
assert len(set(i['id'] for i in ov))==36
assert len(rows('clearance'))==890
assert sum(float(i['nearest_m'])>2500 for i in gp)==13
assert collections.Counter(i['any_pct'] for i in ov)=={'100.0':22,'0.0':13,'99.048':1}
assert sum(all(float(j['gp_radius_upper'])<120 for j in ov[i:i+2]) for i in range(0,36,2))==10
# Regression for the former 0.5-cell offset in the second mask check.
assert [q['pixels'] for q in ov if q['id']=='599857']==['427']
assert {i['frozen'] for i in rows('mapped') if i['source']=='gp4' and i['edge']=='1'}=={'1606','1670'}
c={int(q['id']):q for q in rows('clearance')}
assert all(abs(float(t['gp_radius_upper'])-float(c[int(t['id'])]['upper']))<.4 for t in ov)
print('Overlay summaries and direct-center clearance cross-checks verified')
