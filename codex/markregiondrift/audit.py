from pathlib import Path
import csv,numpy as np
z=list(csv.DictReader(open('results.csv')))
assert len(z)==120
rows=[]
for a,b,c in sorted(set((q['grid'],q['law'],q['prior'])for q in z)):
 sel=[q for q in z if (q['grid'],q['law'],q['prior'])==(a,b,c)]
 region=lambda j:np.array([[int(r[k])for k in 'late100 ever50 ever100 ever200 east100 exit dry censored'.split()] for r in sel if r['region']==j])
 S,N=map(region,['south','north'])
 for x in S,N:
  late,a1,a2,a3,ea,ex,dry,cens=x.T
  assert np.all((a1<=a2)&(a2<=a3)&(late<=a2)&(cens<=ex+dry)&(late+cens<=2048))
 for idx,metric in enumerate('late100 ever50 ever100 ever200 east100 exit dry censored'.split()):
  diff=S[:,idx]-N[:,idx]
  rows.append([a,b,c,metric,6*2048,S[:,idx].sum(),N[:,idx].sum(),np.mean(diff)/2048,np.min(diff)/2048,np.max(diff)/2048,sum(diff>0)])
with open('paired.csv','w')as f:
 w=csv.writer(f,lineterminator='\n');w.writerow('grid law release metric n south north diff min max south_wins'.split());w.writerows(rows)
