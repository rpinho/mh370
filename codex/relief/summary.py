from extract import sites
import csv
def rows(k):return list(csv.DictReader(open(k+'.csv')))
c=rows('central');s=rows('shift')
print(len(c),sum(int(r['n'])for r in c),sum(int(r['dense_flips'])for r in c),max(float(r['dense_max_diff_m']or 0)for r in c))
with open('shift_effect.csv','w')as f:
 w=csv.writer(f);w.writerow('site offset_m distance_m full any100 all100 max_count min_peak_m max_peak_m'.split())
 for k in sites():
  for l in (500,1000):
   for d in (500,800,1000):
    a=[r for r in s if r['site']==k and int(r['shift_m'])==l and int(r['distance'])==d and int(r['n'])==360]
    b=[int(r['blocked100']) for r in a];z=[float(r['peak']) for r in a]
    w.writerow([k,l,d,len(a),sum(i>0 for i in b),sum(i==360 for i in b),max(b,default=''),min(z,default=''),max(z,default='')])
