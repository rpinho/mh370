import csv
def rows(n):return list(csv.DictReader(open(n+'.csv')))
p=rows('pairs');a=rows('local');tr=rows('trends')
assert len(p)==len(set(i['i']for i in p))==len(set(i['j']for i in p))==13
assert max(abs(float(i['difference']))for i in p)==1
assert all(float(i['lo_s'])<0<float(i['hi_s'])and float(i['all_s'])>0>float(i['within_type_s'])and float(i['theil_s'])==0 for i in tr)
assert len(a)==len(set((i['call'],i['rate'])for i in a))==82
for j in ('0','1'):
 q=[r for r in a if r['call']==j]
 x=[float(r['rate'])for r in q if float(r['nominal_max'])>7]
 print('nominal failures',j,x)
lo=max(float(r['best_shift'])-7+float(r['min_max_err'])for r in a)
hi=min(float(r['best_shift'])+7-float(r['min_max_err'])for r in a)
print('common interval',lo,hi);assert lo<=-1.5<=hi
