import json,sys,time
from run_fuel_wind_audit import RealAtmosphere2014,IGRF2014Declination,fit_straight_autopilot
atm=RealAtmosphere2014();igrf=IGRF2014Declination()
step=float(sys.argv[1])
with open('fits%g.jsonl'%step,'w')as f:
 for fl in (290,300,320,350,370,390,400):
  for m in ([780+step*(2*i+1) for i in range(round(40/step))] if step>0 else [780,800,820,840,860]):
   tic=time.time()
   row=fit_straight_autopilot(atm,igrf,'const_true_track',float(fl),'const_mach',m/1000)
   print(json.dumps(row),file=f,flush=True)
   print(fl,m,row['lat_arc7'],row['bfo_chi2'],round(time.time()-tic,2),flush=True)
