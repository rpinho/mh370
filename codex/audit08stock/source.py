from pathlib import Path
import json,csv,math
import numpy as np
from dataclasses import replace
import trajectory_bto as t
from b777_fuel import DEFAULT_B777,RealAtmosphere2014
atm=RealAtmosphere2014();igrf=t.IGRF2014Declination()
def sec(s):
 if not s:return float('nan')
 h,m,v=map(float,s[3:-1].split(':'))
 return t.hms_to_sec(h,m,v,s[:2]=='08')
rows=[json.loads(s)for f in sorted(Path('.').glob('fits*.jsonl'))for s in f.open()]
assert len(rows)==455 and len(set((x['fl_cmd'],x['mach_cmd'])for x in rows))==455
passed=sorted([x for x in rows if x['bto_rms_us']<=60 and x['bfo_rms_hz']<=12 and abs(x['fuel_margin_kg'])<=1000],key=lambda x:-x['lat_arc7'])
assert len(passed)==37
def param(q):return q['fl_cmd'],q['mach_cmd'],q['steer_deg'],sec(q['t_fmt_utc'])
anchor=t.hms_to_sec(0,17,29.416,True)
end=t.BTO_ARC_TIMES_SEC[-1]
def source(r,fuel):
 fl,m,tr,tt=param(r)
 return t.integrate_trajectory(atm,igrf,'const_true_track',tr,fl,'const_mach',m,tt,params=replace(DEFAULT_B777,fuel_1825_total_kg=fuel+500))
def wr(name,rows):
 with open(name+'.csv','w')as f:
  w=csv.DictWriter(f,list(rows[0]));w.writeheader();w.writerows(rows)
if __name__=='__main__':
 output=[]
 for fuel in (37000,37500,38000):
  block=[]
  for j,r in enumerate(passed):
   s=source(r,fuel)
   if fuel==37500:
    assert abs(s.lat_arc7-r['lat_arc7'])<.003
    assert abs(s.fuel_margin_kg-r['fuel_margin_kg'])<2.
    assert abs(s.bto_rms_us-r['bto_rms_us'])<1.
    assert abs(s.bfo_rms_hz-r['bfo_rms_hz'])<.1
    assert (s.fuel_exhaustion_t_sec is None)==(r['exhaustion_utc']is None)
   x=s.fuel_exhaustion_t_sec
   block.append(dict(id=j,fl=r['fl_cmd'],mach=r['mach_cmd'],lat=r['lat_arc7'],usable_kg=fuel,margin=s.fuel_margin_kg,exhaustion_seconds=x,offset_from_assumed=x-anchor if x else None,extra_powered_s=end-x if x else 0,before_arc6=int(x is not None and x<t.BTO_ARC_TIMES_SEC[-2]),within_minute=int(x is not None and abs(x-anchor)<=60),rms_timing=s.bto_rms_us,rms_frequency=s.bfo_rms_hz))
  output.extend(block)
  print(fuel,len(block),sum(bool(q['extra_powered_s'])for q in block),sum(q['within_minute']for q in block),sum(q['before_arc6']for q in block),max(q['extra_powered_s']for q in block))
 wr('source',output)
