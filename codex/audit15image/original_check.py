import csv,json
from original import simulate_smooth_bank_hold,RealAtmosphere2014,IGRF2014Declination
atm=RealAtmosphere2014();igrf=IGRF2014Declination()
computed={(r['tag'],float(r['step'])):float(r['miss_m']) for r in csv.DictReader(open('overpass.csv')) if r['step']!='events' and r['extra_times']=='False'}
with open('original_check.csv','w') as f:
 w=csv.writer(f)
 w.writerow('tag step miss_m difference_m bto_us bfo_hz fuel_margin_kg arc7_lat'.split())
 for k,q in json.load(open('data/tracks.json')).items():
  h,m,s=map(float,q['hold_start_utc'].split('T')[1].rstrip('Z').split(':'))
  for step in [5,2,1,.5,.25] if k=='image_35.6S' else [5,1]:
   a,b=simulate_smooth_bank_hold(atm,igrf,h*3600+m*60+s,q['hold_dur_min'],q['pre_track_deg'],q['hold_axis_deg'],q['straight_leg_min'],1. if q['turn_dir']=='CW_right' else -1.,q['cruise_fl'],q['cruise_mach'],q['steer_deg'],dt_early_sec=step)
   dist=b['viirs_miss_nm']*1852
   row=[k,step,dist,dist-computed[k,step],a.bto_rms_arcs2_7_us,a.bfo_rms_all7_hz,a.fuel_margin_kg,a.lat_arc7]
   print(k,step,*[round(v,4)for v in row[2:]],flush=True)
   w.writerow(row)
   assert abs(row[3])<.01
