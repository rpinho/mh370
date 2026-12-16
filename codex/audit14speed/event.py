from analyze import *
from trajectory_bto import integrate_trajectory,hms_to_sec,SIGMA_BFO_HZ,BFO_CRUISE_TIMES_SEC,IGRF2014Declination
from b777_fuel import RealAtmosphere2014
atm=RealAtmosphere2014();igrf=IGRF2014Declination()
def read(step):return [json.loads(z)for z in open(f'fits{step}.jsonl')]
assert read(0)==source()
def sec(r):
 h,m,s=map(float,r['t_fmt_utc'][3:-1].split(':'))
 return hms_to_sec(h,m,s)
def evaluate(r,delta=None,step=30):
 ts=sec(r) if delta is None else BFO_CRUISE_TIMES_SEC[0]+delta
 tr=integrate_trajectory(atm,igrf,'const_true_track',r['steer_deg'],r['fl_cmd'],'const_mach',r['mach_cmd'],ts,dt_sec=step)
 return [r['fl_cmd'],r['mach_cmd'],step,ts-BFO_CRUISE_TIMES_SEC[0],tr.lat_arc7,tr.lon_arc7,tr.bto_rms_us,tr.bfo_rms_hz,tr.fuel_margin_kg,tr.bfo_pred_hz[0],(tr.bfo_res_hz[0]/SIGMA_BFO_HZ)**2,tr.bfo_chi2,tr.bto_chi2]
row=next(z for z in read(10) if z['fl_cmd']==320 and z['mach_cmd']==.81)
with open('event.csv','w')as f:
 w=csv.writer(f);w.writerow('fl mach dt turn_minus_first_s lat lon bto_rms bfo_rms fuel predicted_first first_chi bfo_chi bto_chi'.split())
 for delta in [None,-.01,.01]:
  for dt in (30,10,3,1):
   q=evaluate(row,delta,dt);print(np.round(q,5));w.writerow(q)
   if delta is None:assert q[6]<60 and q[7]<12 and abs(q[8])<1000
