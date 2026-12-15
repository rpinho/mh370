import csv
def rows(s):return list(csv.DictReader(open(s+'.csv')))
a=rows('cross');l=rows('linear')
assert len(a)==132 and len(l)==len(rows('noise'))==51
assert all(abs(float(q['nonlinear']))<.0001 for q in a if q['name']=='zero')
assert max(float(q['difference'])for q in a)>200
assert min(float(q['max_projection_error'])for q in l)>120
for i in range(4):
 b=[j for j in a if int(j['omit'])==i];print('omit',i,'bounds',sum(float(j['turn_margin'])<1.e-4 for j in b),'max deviation',max(float(j['difference'])for j in b))
