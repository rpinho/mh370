from burn import *
from kinematics_viirs_audit import simulate_smooth_bank_hold
d=json.load(open('study15.json'))
atm=RealAtmosphere2014();igrf=tr.IGRF2014Declination()
anchor=86400+17*60+29.416
def samples():
 for tag,field in [('smooth','smooth_25deg_holds'),('image','viirs_intercept_smooth_25deg_holds')]:
  for key,x in d[field].items():yield tag,key,x
def test(x,stock,dt,scale=1.):
 total,trap=stocks[stock]
 p=replace(DEFAULT_B777,fuel_1825_total_kg=total,unusable_fuel_kg=trap,age_factor=DEFAULT_B777.age_factor*scale)
 r,_=simulate_smooth_bank_hold(atm,igrf,time(x['hold_start_utc']),x['hold_dur_min'],x['pre_track_deg'],x['hold_axis_deg'],x['straight_leg_min'],1 if x['turn_dir']=='CW_right'else -1,x['cruise_fl'],x['cruise_mach'],x['steer_deg'],params=p,dt_early_sec=dt,dt_late_sec=30.)
 return r
def main():
 out=[]
 for tag,key,x in samples():
  for dt in [5.,1.]:
   for stock,scale in [('hub',1.),('boeing',1.),('replay',1.),('free',1.),('free',.94),('boeing',.94)]:
    r=test(x,stock,dt,scale)
    if stock=='hub':base=r
    assert r.lat_arc7==base.lat_arc7 and r.bto_rms_arcs2_7_us==base.bto_rms_arcs2_7_us
    q=dict(tag=tag,lat=key,strict=x['passes_all_strict'],step=dt,stock=stock,scale=scale,hold=x['hold_dur_min'],published_margin=x['fuel_margin_kg'],margin=r.fuel_margin_kg,paired=x['fuel_margin_kg']+r.fuel_margin_kg-base.fuel_margin_kg,early_s=anchor-r.fuel_exhaustion_t_sec if r.fuel_exhaustion_t_sec else None,bt=r.bto_rms_arcs2_7_us,bf=r.bfo_rms_all7_hz,miss_nm=r.extra['viirs_1855_miss_nm'])
    out.append(q)
    if dt==5 and scale==1 and stock in ['hub','boeing']:print(tag,key,stock,np.round([q['margin'],q['early_s'] or 0,q['bt'],q['bf']],2),flush=True)
 wr('holds',out)
if __name__=='__main__':main()
