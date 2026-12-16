import csv,json,math
import numpy as np
from b777_fuel import RealAtmosphere2014,G0,GAMMA_AIR,R_AIR
from trajectory_bto import RADAR_LAT_DEG,RADAR_LON_DEG,RADAR_T_SEC,R_EARTH_MEAN_KM,predict_bfo_hz,_ground_vel_from_steering,haversine_nm
atm=RealAtmosphere2014()
tracks=json.load(open('data/tracks.json'))
bursts=list(csv.DictReader(open('data/call1_rx_bursts.csv')))
t=np.array([float(q['t_sec']) for q in bursts]);obs=np.array([float(q['bfo_hz']) for q in bursts])
status=['Status Report' in q['su_type'] for q in bursts]
epoch=67198.
assert len(t)==51 and sum(status)==6 and len(tracks)==6
def rms(x):return np.mean(x*x)**.5
def simulate(d,mode,duration,step):
 h,m,s=map(float,d['hold_start_utc'].split('T')[1].rstrip('Z').split(':'))
 entry=h*3600+m*60+s
 start=entry-duration*{'step':0,'before':1,'center':.5,'after':0}[mode]
 change=d['cruise_fl']*100-35000
 track=d['pre_track_deg'];axis=d['hold_axis_deg']
 assert abs(track-axis)<180 and d['straight_leg_min']*60>max(t)-entry
 grid=np.unique(np.r_[np.arange(RADAR_T_SEC,max(t),step),entry,t,epoch,start,min(max(t),start+duration)])
 lat,lon=RADAR_LAT_DEG,RADAR_LON_DEG
 trace={};aligned=None
 def state(at):
  if duration==0:blend,rate=float(at>=entry),0.
  else:
   x=min(1.,max(0.,(at-start)/duration))
   blend=x*x*(3-2*x);rate=6*x*(1-x)/duration
  alt=35000+blend*change
  mach=.84+blend*(d['cruise_mach']-.84)
  vz=change*rate*.3048
  u,v,T,_=atm.sample(at,alt/100,lat,lon)
  tas=mach*math.sqrt(GAMMA_AIR*R_AIR*T)
  return alt,vz,u,v,math.sqrt(tas**2-vz**2)
 def motion(state,angle):return _ground_vel_from_steering('const_true_track',angle,state[4],state[2],state[3],0)[:2]
 for i,a in enumerate(grid):
  if a==entry:pos=lat,lon
  if a>=t.min():
   st=state(a);ve,vn=motion(st,track)
   trace[a]=(predict_bfo_hz(a,lat,lon,st[0],ve,vn,st[1]),st[1]/.00508,track)
  if i==len(grid)-1:break
  b=grid[i+1];dt=b-a;st=state((a+b)/2)
  rate=math.degrees(G0*math.tan(math.radians(25))/st[4])
  delta=max(-rate*dt,min(rate*dt,axis-track)) if a>=entry else 0.
  if a>=entry and abs(axis-track)<=rate*dt and aligned is None:aligned=a+abs(axis-track)/rate
  ve,vn=motion(st,track+delta/2)
  track+=delta
  dy=math.degrees(vn*dt/(R_EARTH_MEAN_KM*1000))
  lon+=math.degrees(ve*dt/(R_EARTH_MEAN_KM*1000*math.cos(math.radians(lat+dy/2))))
  lat+=dy
 y=np.array([trace[a][0]for a in t]);z=y-obs
 return dict(epoch_res=trace[epoch][0]-88,entry_error_m=1852*haversine_nm(*pos,d['hold_entry_lat'],d['hold_entry_lon']),rms=rms(z),shape=rms(z-z.mean()),status_rms=rms(z[status]),peak_descent_fpm=-90*change/duration if duration else 0,epoch_vz_fpm=trace[epoch][1],first_vz_fpm=trace[t.min()][1],last_vz_fpm=trace[t.max()][1],alignment_s=aligned-t.min(),lat=lat,lon=lon)
rows=[]
for tag,d in tracks.items():
 for mode,duration in [('step',0)]+[(k,n) for k in ('before','center','after') for n in (120,180,240)]:
  p=simulate(d,mode,duration,1)
  q=simulate(d,mode,duration,2)
  if mode=='step':base=p
  diff=1852*haversine_nm(base['lat'],base['lon'],p['lat'],p['lon'])
  rows.append(dict(tag=tag,source_pass=d['passes_all_strict'],mode=mode,duration=duration,drop_ft=35000-100*d['cruise_fl'],source_epoch=d['bfo_1839_res_hz'],end_shift_m=diff,rms_step_diff=abs(p['rms']-q['rms']),**p))
  if mode=='step' or (d['passes_all_strict'] and duration==180):print(tag,mode,d['bfo_1839_res_hz'],*np.round([p[x]for x in ['epoch_res','entry_error_m','rms','shape','alignment_s']]+[diff],3),flush=True)
with open('comparisons.csv','w') as f:
 out=csv.DictWriter(f,fieldnames=rows[0]);out.writeheader();out.writerows(rows)
