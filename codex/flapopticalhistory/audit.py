from collect import *
import math,csv,statistics
pairs=list(csv.DictReader(open('pairs.csv')))
rows={}
for n,b,u in inventory():
 lines=(raw/(n+'.ascii')).read_text().splitlines()[2:]
 v={}
 for i,l in enumerate(lines):
  for j,z in enumerate(l.split(',')[1:]):
   if int(z)!=-32767:
    v[(i,j)]=int(z)*(.0002 if b=='Kd_490' else .0001)+(0 if b=='Kd_490' else 2.5)
 rows[n]=v
for b in ('Kd_490','adg_443'):
 w=[math.cos(math.radians(37+(i+.5)/24)) for i in range(48)]
 hits=0;valid=0;summary=[]
 for y in range(2003,2025):
  if y==2014:continue
  means=[]
  for d in (65,73,81,89,97):
   if y==2022 and d>81:continue
   a=rows['2014'+str(d).zfill(3)+'_'+b];z=rows[str(y)+str(d).zfill(3)+'_'+b]
   ks=a.keys()&z.keys()
   diff=math.fsum((a[i,j]-z[i,j])*w[i] for i,j in ks)/math.fsum(w[i] for i,j in ks)
   hit,=[r for r in pairs if r['band']==b and r['window']==str(d) and r['compared']==str(y)]
   assert abs(diff-float(hit['delta_2014']))<5.1e-11
   hits+=diff>0;valid+=1;means.append(diff)
  if len(means)==5:summary.append(statistics.mean(means))
 print(b,'pairwise gains dates and full years',hits,valid,sum(x>0 for x in summary),len(summary),'closest 5-window margin',round(min(summary),7))
