from overpass import *
from itertools import product
rows=[]
for tag,d in tracks.items():
 if not tag.startswith('image'):continue
 keys=['offset','pre_track_deg','hold_axis_deg','straight_leg_min','cruise_fl','cruise_mach']
 limits=np.array([.05,.005,.005,.005,.05,.00005])
 base,events=model(d,0)
 assert abs(miss(base)-miss(model(d,0,limit=20)[0]))<.1
 for i in product([-1,1],repeat=6):
  shift=limits*i
  z=dict(d,offset=0.)
  for a,b in zip(keys,shift):z[a]+=b
  out,_=model(z,0,limit=20)
  rows.append([tag,*shift,miss(out)])
 vals=[r[-1]for r in rows if r[0]==tag]
 print(tag,len(vals),min(vals),max(vals),flush=True)
with open('corners.csv','w') as f:
 w=csv.writer(f);w.writerow(['tag',*keys,'miss_m']);w.writerows(rows)
