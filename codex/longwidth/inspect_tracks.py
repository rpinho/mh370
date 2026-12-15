import csv
def rows(b):return list(csv.DictReader(open(b+'.csv')))
def describe(r):
 for k in ['check_m','tmax','trms','fmax','f1839','f2314','max2314','held']:
  z=[abs(float(i[k])) for i in r if i[k]]
  if z:print(k,round(min(z),3),round(max(z),3),sum(x>(7 if k.startswith('f') or k.startswith('max') else 29)for x in z))
 print('pass',sum(int(i['pass'])for i in r),'of',len(r))
for mode in ['fixed','bend','bend_speed']:
 v=[i for i in rows('fit')if i['mode']==mode]
 print(mode);describe(v)
 print({w:[i['site']for i in v if i['pass']=='1' and i['cal']==w]for w in ['ERA5','R1','R2']})
for a in range(4):
 v=[i for i in rows('hold')if i['omit']==str(a)]
 print(a);describe(v)
fits=rows('fit');hold=rows('hold');states=rows('states')
assert len(fits)==153 and len(hold)==204 and len(states)==len(set((r['site'],r['cal'])for r in states))==51
assert all(float(i['score'])<1 for i in states)
passing=[i for i in fits if i['pass']=='1']
assert len(passing)==29 and all(i['mode']=='bend_speed' and float(i['max2314'])>7 for i in passing)
assert all((i['pass']=='1')==(i['cal']=='ERA5' or int(i['site'])>=15) for i in fits if i['mode']=='bend_speed')
assert all(abs(float(i['held']))>53.5 and i['pass']=='0'for i in hold)
print('Verified end-to-end')
