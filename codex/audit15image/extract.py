import json,sys
d=json.load(open(sys.argv[1]))
keys='hold_start_utc hold_dur_min steer_deg turn_dir viirs_1855_miss_km pre_track_deg hold_axis_deg hold_entry_lat hold_entry_lon cruise_fl cruise_mach straight_leg_min bfo_1839_res_hz passes_all_strict'.split()
a={k+'_'+b:{z:q[z]for z in keys}for k,key in [('smooth','smooth_25deg_holds'),('image','viirs_intercept_smooth_25deg_holds')]for b,q in d[key].items()}
json.dump(a,open('data/tracks.json','w'),indent=2)
