import csv
r=list(csv.DictReader(open('light.csv')))
assert len(set((x['site'],x['wind'],x['mode'])for x in r))==len(r)==153
for m,k in [('bend_speed',18.68265),('timings',40.50341),('joint',4.05910)]:
 a=[q for q in r if q['mode']==m]
 best=min(a,key=lambda x:float(x['km']))
 assert abs(float(best['km'])-k)<1e-4
 assert all(float(q['error_m'])<.001 and float(q['step_m'])<.01 for q in a)
 print(m,best)
