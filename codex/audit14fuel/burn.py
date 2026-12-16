import json,csv
from dataclasses import replace
import trajectory_bto as tr
from b777_fuel import RealAtmosphere2014,DEFAULT_B777
import numpy as np
hub=json.load(open('study8.json'))
def rows(step):
 return [json.loads(s)for s in open('fits%g.jsonl'%step)]
steps=[20,10,5,2.5,1.25]
sweep=sum([rows(step if step!=20 else 0)for step in steps],[])
targets=hub['target_latitude_audit']
allrows=sweep+targets
assert len(sweep)==len(set((x['fl_cmd'],x['mach_cmd'])for x in sweep))==455
assert sweep[:35]==hub['sweep_results'][:35] and len(targets)==45
table3=(73908+(75425-73908)*159/(.092*3600))*.45359237
stocks=dict(hub=(38000,500),boeing=(table3,500),free=(table3,0),replay=(34135.57876076848,500),low=(37500,500),high=(38500,500))
def wr(name,group):
 with open(name+'.csv','w') as f:
  w=csv.DictWriter(f,list(group[0]));w.writeheader();w.writerows(group)
def time(s):
 h,m,ss=map(float,s[3:-1].split(':'))
 return h*3600+m*60+ss
def generate():
 atm=RealAtmosphere2014();igrf=tr.IGRF2014Declination()
 out=[]
 for j,x in enumerate(allrows):
  fl,m=(x['fl_cmd'],x['mach_cmd'])if j<455 else(x['fl'],x['required_mach'])
  q=dict(j=j,fl=fl,mach=m,source=x['fuel_margin_kg'])
  for name,(total,unavailable) in stocks.items():
   params=replace(DEFAULT_B777,fuel_1825_total_kg=total,unusable_fuel_kg=unavailable)
   r=tr.integrate_trajectory(atm,igrf,x['mode'],x['steer_deg'],fl,'const_mach',m,time(x['t_fmt_utc']),params=params)
   if name=='hub':reference=r
   assert r.lat_arc7==reference.lat_arc7 and r.bto_chi2==reference.bto_chi2 and r.bfo_chi2==reference.bfo_chi2
   q[name]=r.fuel_margin_kg
  out.append(q)
  if (j+1)%100==0:print('completed',j+1,flush=True)
 for group in [out[:455],out[455:]]:print('margin errors',max(abs(x['hub']-x['source'])for x in group))
 wr('runs',out)
if __name__=='__main__':generate()
