from bound import *
from b777_fuel import R_AIR
from fork_a_kinematics import fuel_flow_with_bank
from scipy.optimize import brentq
speed=.845*sqrt(GAMMA_AIR*R_AIR*(atm.air.max()+.01))+np.hypot(np.max(abs(atm.uwnd)),np.max(abs(atm.vwnd)))
speed_limit=350.
assert speed<speed_limit
def min_lat(t):
 return tr.RADAR_LAT_DEG-np.degrees(speed_limit*(t-tr.RADAR_T_SEC)/(tr.R_EARTH_MEAN_KM*1000))
def weather(lo,hi):
 # pressure breakpoints, including endpoints
 a,b=sorted(np.log([fl_to_hpa(lo),fl_to_hpa(hi)]))
 cube=[]
 for v in [a,b,*[j for j in atm.log_p if a<j<b]]:
  i=np.searchsorted(atm.log_p,v)-1
  z=(v-atm.log_p[i])/(atm.log_p[i+1]-atm.log_p[i])
  cube.append(atm.air[:,i]*(1-z)+atm.air[:,i+1]*z)
 A=np.array(cube).min(axis=(0,3))
 # For any latitude, allow both lat nodes and all points to the north.
 # Minimize over all longitudes and levels before interpolating in time (lower bound).
 A=np.minimum.accumulate(A[:,::-1],axis=1)[:,::-1]
 def lower(t,end):
  l=np.searchsorted(atm.lat,min_lat(end))-1
  col=A[:,max(l,0)]
  vals=np.interp([t,end],atm.t_sec,col)
  return min(*vals,*col[(atm.t_sec>t)&(atm.t_sec<end)])-.01
 return lower
def refine_bound(name,lo,hi,mlo,mhi,first):
 c=coeff(lo,hi,mlo);c0=coeff(350,350,.84)
 rate0=min((c0@[1.,v*v])/(c@[1.,v*v])for v in [174300,213252])
 T,T0=temp(lo,hi),temp(350,350)
 post=weather(lo,hi);pre=weather(350,350)
 # throughout [a,b] source step evaluation time lies in [a-60,b]
 times=np.unique(np.r_[np.arange(start,last,60.),anchor,last])
 checks=[];gain=[]
 for a,b in zip(times,times[1:]):
  tick=max(start,a-60.001)
  f0=rate0*sqrt(pre(tick,b)/T0)
  f=sqrt(post(tick,b)/T)
  g=f0 if b<first-.01 else min(f0,f)
  checks.append(dict(domain=name,a=a,b=b,factor=g,south_floor=min_lat(b),T0=pre(tick,b),T=post(tick,b)))
  gain.append(g)
 # independent lower-rate stress at sampled reachable points, including evaluations earlier than current time
 rng=np.random.default_rng(413)
 ratios=[]
 for n in range(4096):
  t=rng.uniform(start,last);k=np.searchsorted(times,t)-1
  earlier=max(start,t-rng.uniform(0,60))
  fl,m=(350.,.84)if earlier<first or n%4==0 else (rng.uniform(lo,hi),rng.uniform(mlo,mhi))
  _,_,tt,_=atm.sample(earlier,fl,rng.uniform(min_lat(earlier),20),rng.uniform(60,150))
  mass=rng.uniform(174300.,213252.)
  flow=fuel_flow_with_bank(mass,fl,m,tt,rng.uniform(0.,25.))['ff_kg_s']
  ratios.append(flow/((c@[1.,mass**2])*gain[k]))
 assert min(ratios)>1.
 budget=np.r_[0.,np.cumsum(np.diff(times)*gain)]
 powered=np.interp(anchor,times,budget)
 results=[]
 print(name,'speed',speed,'minimum ratio',min(ratios),'gain',powered-(anchor-start))
 for stock,(total,trap) in stocks.items():
  d=duration(total,trap,c)
  floor=c@[1.,(p.zfw_kg+trap-100)**2]
  deficit=max(0.,budget[-1]-d)*floor
  early=anchor-np.interp(d,budget,times)if d<=budget[-1]else None
  kg=brentq(lambda m:duration(m,trap,c)-powered,31000,38500)
  results.append(dict(domain=name,stock=stock,total=total,trap=trap,duration=d,required=powered,at_least_early_s=early,min_deficit=deficit,min_stock=kg,flow_ratio=d/powered))
  print(stock,np.round([early or 0,deficit,kg,d/powered],4))
 return results,checks
if __name__=='__main__':
 rows=[];control=[]
 for spec in [('initial',310,350,.790,.845,tr.hms_to_sec(18,34,0)),('refine',320,338,.805,.835,tr.hms_to_sec(18,36,0))]:
  z,q=refine_bound(*spec);rows.extend(z);control.extend(q)
 wr('reach',rows);wr('weather',control)
