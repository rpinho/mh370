from overpass import atm,miss,tracks,t0,stop
from trajectory_bto import (haversine_nm,BTO_ARC_TIMES_SEC as tt,BFO_CRUISE_TIMES_SEC as tf,BTO_ARC_OBS_US as ot,BFO_CRUISE_OBS_HZ as of,predict_bfo_hz,predict_bto_us,R_EARTH_MEAN_KM)
from b777_fuel import G0,DEFAULT_B777 as P,R_AIR,GAMMA_AIR
from fork_a_kinematics import fuel_flow_with_bank
import math,csv,numpy as np
from scipy.integrate import solve_ivp
fix={(r['tag'],int(r['duration'])):(float(r['entry_delay_s']),float(r['additional_leg_s'])) for r in csv.DictReader(open('repair.csv'))}
fac=180/math.pi/(1000*R_EARTH_MEAN_KM)
def run(d,dur,shift,legchange,limit,exitshift=0,command=25,diagnostics=None,spacing=.25,goal=(5.357,94.208)):
 h,m,s=map(float,d['hold_start_utc'].split('T')[1].rstrip('Z').split(':'))
 entry=h*3600+m*60+s+shift
 end=entry+d['hold_dur_min']*60+exitshift
 leg=d['straight_leg_min']*60+legchange
 axis=d['hold_axis_deg'];sgn=1 if d['turn_dir']=='CW_right' else -1
 def state(t,p,turn,pre):
  if dur:
   a=min(1.,max(0.,(t-entry+dur)/dur))
   x=a*a*(3-2*a);up=6*a*(1-a)*(d['cruise_fl']-350)*30.48/dur
  else:x=float(not pre);up=0.
  fl=350+(d['cruise_fl']-350)*x
  mach=.84+(d['cruise_mach']-.84)*x
  u,v,T,_=atm.sample(t,fl,*p[:2])
  speed=math.sqrt(mach**2*GAMMA_AIR*R_AIR*T-up*up)
  tr=math.radians(p[2])
  sn,cs=math.sin(tr),math.cos(tr)
  gs=sn*u+cs*v+math.sqrt(speed**2-(cs*u-sn*v)**2)
  burn=fuel_flow_with_bank(max(P.zfw_kg+P.unusable_fuel_kg,p[3]),fl,mach,T,25 if turn else 0)['ff_kg_s']
  return gs*sn,gs*cs,up,fl*100,burn,math.degrees(G0*math.tan(math.radians(command))/speed)
 points={}
 def segment(a,b,p,aim=None,pre=False):
  sign=0 if aim is None else np.sign(aim-p[2])
  def f(t,p):
   e,n,_,_,burn,rate=state(t,p,sign,pre)
   return [n*fac,e*fac/math.cos(math.radians(p[0])),rate*sign,-burn]
  def event(t,p):return p[2]-aim
  event.terminal=True
  z=solve_ivp(f,(a,b),p,dense_output=True,events=event if aim is not None else None,method='DOP853',rtol=1e-10,atol=1e-10,max_step=limit)
  assert z.success
  if diagnostics is not None and sign and z.t[-1]-a>.5:
   times=np.linspace(a,z.t[-1],max(10,int((z.t[-1]-a)/spacing)+1))
   vec=[]
   for t,q in zip(times,z.sol(times).T):
    e,n,*_=state(t,q,sign,pre)
    u,v,*_=atm.sample(t,d['cruise_fl'],q[0],q[1])
    vec.append([e-u,n-v])
   e,n=np.array(vec).T
   heading=np.unwrap(np.arctan2(e,n))
   vz=np.hypot(e,n)
   rate=np.gradient(heading,times,edge_order=2)
   bank=np.degrees(np.arctan(vz*np.abs(rate)/G0))
   diagnostics.append([a,z.t[-1],min(bank),max(bank),np.mean(bank>25.01)])
  for stamp in [*tt,*tf,stop]:
   if a<=stamp<=z.t[-1]:points[stamp]=z.sol(stamp)
  return z.t[-1],z.y[:,-1]
 t,p=segment(t0,entry,[6.50,96.50,d['pre_track_deg'],P.mass_1825_kg+352],pre=True)
 while t<end:
  t,p=segment(t,end,p,axis)
  if t>=end:break
  t,p=segment(t,min(t+leg,end),p)
  axis+=sgn*180
 diff=(d['steer_deg']-p[2]+180)%360-180
 t,p=segment(t,tt[-1],p,p[2]+diff)
 if t<tt[-1]:t,p=segment(t,tt[-1],p)
 assert t==tt[-1]
 bt=[];bf=[]
 for a in tt:
  q=points[a];alt=state(a,q,0,a<entry)[3]
  bt.append(predict_bto_us(a,*q[:2],alt))
 for a in tf:
  q=points[a];e,n,up,alt,*_=state(a,q,0,a<entry)
  bf.append(predict_bfo_hz(a,*q[:2],alt,e,n,up))
 err=bt-ot;freq=bf-of
 fuel=P.usable_fuel_1825_kg-(points[tt[0]][3]-p[3])
 return np.r_[1852*haversine_nm(*points[stop][:2],*goal),np.mean(err[1:]**2)**.5,np.mean(freq**2)**.5,fuel,p[:2],err,freq]
if __name__=='__main__':
 with open('route.csv','w') as f:
  w=csv.writer(f);w.writerow('tag duration timing miss_m bto_rms bfo_rms fuel_proxy arc7_lat arc7_lon'.split()+['bt'+str(i+1) for i in range(7)]+['bf'+str(i+1)for i in range(7)])
  for tag,d in tracks.items():
   for dur in (0,180):
    for mode in (['fixed','image_fit']if tag.startswith('image')else ['fixed']):
     x=fix[tag,dur] if mode=='image_fit' else (0,0)
     res=run(d,dur,*x,60)
     if tag=='image_35.6S':
      check=run(d,dur,*x,12)
      print('check',np.round((check-res)[:4],4),flush=True)
      assert max(abs(check-res))<.1
     print(tag,dur,mode,*np.round(res[:5],3),flush=True)
     w.writerow([tag,dur,mode,*res])
