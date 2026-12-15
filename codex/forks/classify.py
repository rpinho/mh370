"""Overlay endpoints on the two public survey estimates."""
import sys, csv, numpy as np
sys.path[:0]=['../joint']
from broad import ag,ao,ga,oi,sh,p,band,Case
masks={'model1':ag.union(ao),'model2':ga.union(oi)}
arc=band(Case())
rows=[]
for row in csv.DictReader(open('endpoints.csv')):
 pt=p(sh.Point(float(row['lon']),float(row['lat'])))
 res={k:round((g.distance(pt) if not g.contains(pt) else -g.boundary.distance(pt))/1000,4) for k,g in masks.items()}
 rows.append({**{k:row[k] for k in ('hold_s','delta_s','lon','lat','offset_km')},'arc_nm':round(arc.distance(pt)/1852,3),**res})
with open('mask.csv','w') as f:
 w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
for r in rows:
 if min(r['model1'],r['model2'])>0 or float(r['hold_s']) in (0,20,60,80):print(*[round(float(v),3) for v in r.values()])
