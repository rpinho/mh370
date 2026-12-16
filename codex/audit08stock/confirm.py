from summarize import *
from extend import grid
from scores import *
from scipy.integrate import solve_ivp
from b777_fuel import fuel_flow_kg_s
def validate(q):
 fl,m,tr,tm=q['fl'],q['mach'],q['steer'],q['turn']
 def kin(clock,pt):
  ma,h,vertical,track=schedule(clock,fl,m,tr,tm,'center')
  u,v,temp,_=atm.sample(clock,h/30.48,*pt)
  tas=ma*math.sqrt(GAMMA_AIR*R_AIR*temp)
  ve,vn,_=t._ground_vel_from_steering('const_true_track',math.degrees(track),math.sqrt(tas*tas-vertical**2),u,v,0)
  return ve,vn,h,vertical
 def ode(clock,pt):
  ve,vn,*_=kin(clock,pt)
  return math.degrees(vn/R),math.degrees(ve/R/math.cos(math.radians(pt[0])))
 gridtime=np.unique(np.r_[B,phone,early,anchor])
 z=solve_ivp(ode,(start,anchor),[6.50,96.50],t_eval=gridtime,rtol=2e-10,atol=2e-10,max_step=60,method='DOP853')
 assert z.success
 bt=[];bf=[]
 for dt,pt in zip(gridtime,z.y.T):
  ve,vn,h,vz=kin(dt,pt)
  bt.append(t.predict_bto_us(dt,*pt,h/.3048))
  bf.append(t.predict_bfo_hz(dt,*pt,h/.3048,ve,vn,vz))
 p=flight(times(1),fl,m,tr,tm,'center')
 return np.max(abs(timing(p,gridtime)-bt)),np.max(abs(freq(p,gridtime)-bf))
if __name__=='__main__':
 tt=[]
 for q in load('fresh'):
  j=int(q['id'])
  if not flags(q)['full']:continue
  a,b,n,ok=fit(grid[j],'center',1.,True);assert ok
  x=diagnostics(j,'center','verify',a,b,.5,grid)
  bt,bf=validate(q)
  tt.append(dict(id=j,delta_turn=b-q['turn'],delta_steer=a-q['steer'],delta_call=x['call_51']-q['call_51'],delta_rms=x['rms26']-q['rms26'],delta_fuel=x['req']-q['req'],delta_arc=max(abs(x[k]-q[k])for k in q if k.startswith('arc7_')),agreement=other(x)['all4']==other(q)['all4'] and flags(x)['full']==flags(q)['full'],independent_us=bt,independent_hz=bf))
 wr('checks',tt)
 for k in tt[0]:print(k,max(abs(x[k])for x in tt))
 print(sum(bool(x['agreement'])for x in tt))
