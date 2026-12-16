import csv,math,json
import numpy as np
from scipy.integrate import solve_ivp
from b777_fuel import RealAtmosphere2014,G0,GAMMA_AIR,R_AIR
from trajectory_bto import R_EARTH_MEAN_KM,_ground_vel_from_steering,haversine_nm
atm=RealAtmosphere2014()
tracks=json.load(open('data/tracks.json'))
t0=18*3600+22*60+12
stop=18*3600+55*60+37
target=(5.357,94.208)
def miss(p):return 1852*haversine_nm(*p[:2],*target)
def model(d,dur,step=None,extra=False,limit=3,command=25):
 h,m,s=map(float,d['hold_start_utc'].split('T')[1].rstrip('Z').split(':'))
 entry=h*3600+m*60+s+d.get("offset",0.)
 axis=d['hold_axis_deg'];leg=d['straight_leg_min']*60;sign=1 if d['turn_dir']=='CW_right' else -1
 p=np.array([6.5,96.5,d['pre_track_deg']])
 def env(t,p):
  if dur==0:x=float(t>=entry);vz=0.
  else:
   a=min(1.,max(0.,(t-entry+dur)/dur))
   x=a*a*(3-2*a);vz=6*a*(1-a)*(d['cruise_fl']-350)*30.48/dur
  H=350+(d['cruise_fl']-350)*x
  u,v,T,_=atm.sample(t,H,*p[:2])
  tas=(.84+x*(d['cruise_mach']-.84))*math.sqrt(GAMMA_AIR*R_AIR*T)
  return math.sqrt(tas*tas-vz*vz),u,v
 def rate(tas):return math.degrees(G0*math.tan(math.radians(command))/tas)
 def vel(track,flow):return _ground_vel_from_steering('const_true_track',track,*flow,0.)[:2]
 fac=180/math.pi/(R_EARTH_MEAN_KM*1000)
 boundaries=[]
 if step:
  grid=np.unique(np.r_[np.arange(t0,stop,step),entry,stop,67198.,66327.,np.arange(67195.354,67256.355,1.) if extra else []])
  turn=axis;remain=0.
  for t,b in zip(grid,grid[1:]):
   dt=b-t
   flow=env(t,p)
   change=0.
   if t>=entry:
    if turn is None:
     remain-=dt
     if remain<=1.e-6:
      turn=p[2]+180*sign;boundaries.append(b-entry)
    else:
     delta=turn-p[2];maxstep=dt*rate(flow[0])
     if abs(delta)<=maxstep+1.e-6:
      change=delta;turn=None;remain=leg;boundaries.append(b-entry)
     else:change=math.copysign(maxstep,delta)
   ve,vn=vel(p[2]+change/2,flow)
   dy=vn*fac*dt
   p+=np.array([dy,ve*fac*dt/math.cos(math.radians(p[0]+dy/2)),change])
 else:
  # Split at the actual end of each turn, avoiding rounding to a time grid.
  def segment(t,end,p,direction=0,goal=None):
   def f(a,q):
    flow=env(min(a,entry-1.e-7) if end==entry else a,q)
    ve,vn=vel(q[2],flow)
    return [vn*fac,ve*fac/math.cos(math.radians(q[0])),direction*rate(flow[0])]
   def event(a,q):return q[2]-goal
   event.terminal=True
   z=solve_ivp(f,(t,end),p,rtol=1.e-10,atol=1.e-11,max_step=limit,events=event if goal is not None else None)
   assert z.success
   return z.t[-1],z.y[:,-1]
  t,p=segment(t0,entry,p)
  goal=axis
  while t<stop:
   t,p=segment(t,stop,p,np.sign(goal-p[2]),goal)
   if t>=stop:break
   boundaries.append(t-entry)
   t,p=segment(t,min(t+leg,stop),p)
   if t>=stop:break
   boundaries.append(t-entry)
   goal+=sign*180
 return p,boundaries
if __name__=='__main__':
 rows=[]
 for k,d in tracks.items():
  for duration in [0,120,180,240]:
   if not k.startswith('image') and duration:continue
   for step,extra in ([(5,False),(5,True),(2,False),(1,False),(.5,False),(.25,False),(None,False)] if not duration else [(None,False)]):
    p,times=model(d,duration,step,extra)
    rows.append([k,duration,step or 'events',extra,d['viirs_1855_miss_km']*1000,miss(p),*p,*times])
    if step in (5,None,.25):print(k,duration,step,extra,round(miss(p),2),np.round(times,2),flush=True)
 with open('overpass.csv','w') as f:
  out=csv.writer(f);out.writerow(['tag','descent_s','step','extra_times','published_m','miss_m','lat','lon','track']+['boundary_'+str(i+1) for i in range(max(len(r) for r in rows)-9)])
  for r in rows:out.writerow(r+['']*(max(len(q)for q in rows)-len(r)))
