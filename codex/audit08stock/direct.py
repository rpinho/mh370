from bench import *
def assess8():
 hub=json.load(open('study8.json'))
 out=[]
 stocks=[('hub',38000,500),('table3',F+(75425-73908)*lb*159/(.092*3600),500),('table3free',F+(75425-73908)*lb*159/(.092*3600),0),('earlier',float(list(csv.DictReader(open('segments.csv')))[4]['at1825']),500)]
 for name,total,trap in stocks:
  p=replace(DEFAULT_B777,fuel_1825_total_kg=total,unusable_fuel_kg=trap)
  for j,x in enumerate(hub['sweep_results']):
   step=isinstance(x['fl_cmd'],str)
   a=t.integrate_trajectory(atm,igrf,x['mode'],x['steer_deg'],350 if step else x['fl_cmd'],x['speed_mode'],x['mach_cmd'],sec(x['t_fmt_utc']),step_climb=step,params=p)
   y=a.fuel_margin_kg
   f=a.bto_rms_us<=60
   out.append(dict(case=name,row=j,stock=total,trap=trap,lat=a.lat_arc7,fl=x['fl_cmd'],mach=x['mach_cmd'],bto=a.bto_rms_us,bfo=a.bfo_rms_hz,margin=y,seconds_early=(anchor-a.fuel_exhaustion_t_sec if a.fuel_exhaustion_t_sec else ''),timing=int(f),broad=int(f and abs(y)<=1500),strict=int(f and abs(y)<=1000 and a.bfo_rms_hz<=12),margin_change=y-x['fuel_margin_kg']))
  z=out[-55:]
  active=[q for q in z if q['timing']]
  print(name,[sum(v[k]for v in z)for k in ('timing','broad','strict')], 'best margin', max(v['margin']for v in active),'rows',[q['row']for q in z if q['strict']], 'max difference',max(abs(v['margin_change'])for v in z),flush=True)
 wr('direct',out)
if __name__=='__main__':assess8()
