from source import *
from b777_fuel import R_AIR, GAMMA_AIR,G0,H_TROP_M,T_TROP_K,P_TROP_PA,P0_PA,T0_K,LAPSE_K_M
from scipy.ndimage import map_coordinates
from scipy.integrate import cumulative_trapezoid as cum
from scipy.optimize import least_squares
with open('call.csv')as f:bursts=list(csv.DictReader(f))
phone=67195.354+np.array([float(q['t']) for q in bursts])
obs=np.array([float(q['observed'])for q in bursts])
status=np.array([q['status']=='True'for q in bursts])
early=np.array([t.hms_to_sec(18,28,5.904),t.hms_to_sec(18,28,14.904)])
events=np.unique(np.r_[phone,t.BTO_ARC_TIMES_SEC[:-1],t.BFO_CRUISE_TIMES_SEC,early,anchor+np.array([-60,0,60])])
B=t.BTO_ARC_TIMES_SEC[1:6];start=t.RADAR_T_SEC
R=t.R_EARTH_MEAN_KM*1000
opts={'center':0,'before':-230,'after':230}
def times(dt):
 return np.unique(np.r_[events,np.arange(start,67800.,dt),np.arange(67800.,anchor+60,10*dt)])
def pres(h):
 return np.where(h<=H_TROP_M,P0_PA*(1-LAPSE_K_M*h/T0_K)**(G0/R_AIR/LAPSE_K_M),P_TROP_PA*np.exp(-G0*(h-H_TROP_M)/(R_AIR*T_TROP_K)))
def schedule(ts,fl,mach,track,turn,mode):
 s=np.clip(ts-turn+80,0,160);w=np.minimum(s,160-s)
 prog=np.where(w<15,w*w/30,w-7.5)/145
 trk=300+(track-300)*np.where(s<=80,prog,1-prog)
 u=np.clip((ts-turn-opts[mode]+150)/300,0,1)
 a=u*u*(3-2*u);h=35000*.3048+(fl-350)*30.48*a
 vz=6*u*(1-u)*(fl-350)*30.48/300
 return .84+a*(mach-.84),h,vz,np.radians(trk)
def flight(ts,fl,mach,track,turn,mode):
 assert turn+opts[mode]-150>=ts[0]-.0001
 m,h,vz,tr=schedule(ts,fl,mach,track,turn,mode)
 px=pres(h);c=np.cos(tr);s=np.sin(tr)
 ii=(ts-atm._t0)/atm._dt
 ip=np.interp(np.log(px/100),atm.log_p,np.arange(len(atm.log_p)))
 lat=np.full_like(ts,6.5);lon=np.full_like(ts,96.5)
 def f(x):return cum(x,ts,initial=0.)
 for loop in range(18):
  u,v,T=[map_coordinates(array,[ii,ip,(lat-atm._lat0)/atm._dlat,(lon-atm._lon0)/atm._dlon],order=1,mode='nearest') for array in (atm.uwnd,atm.vwnd,atm.air)]
  tas=m*np.sqrt(GAMMA_AIR*R_AIR*T)
  gs=u*s+v*c+np.sqrt(tas**2-vz**2-(u*c-v*s)**2)
  ve,vn=gs*s,gs*c
  la=6.5+np.degrees(f(vn)/R);lo=96.5+np.degrees(f(ve/np.cos(np.radians(la)))/R)
  err=max(np.max(abs(la-lat)),np.max(abs(lo-lon)))
  lat,lon=la,lo
  if err<1e-9:break
 assert err<1e-9 and lat.min()>-50 and lat.max()<15 and lon.min()>70 and lon.max()<125
 return dict(ts=ts,lat=lat,lon=lon,h=h,vz=vz,ve=ve,vn=vn,gs=gs,m=m,qS=.5*GAMMA_AIR*px*m*m*DEFAULT_B777.wing_area_m2,tas=tas,u=u,v=v,T=T)
def indices(p,ts):
 i=np.searchsorted(p['ts'],ts);assert np.all(p['ts'][i]==ts);return i
def timing(p,ts):
 return np.array([t.predict_bto_us(p['ts'][i],p['lat'][i],p['lon'][i],p['h'][i]/.3048)for i in indices(p,ts)])
def freq(p,ts):
 return np.array([t.predict_bfo_hz(p['ts'][i],p['lat'][i],p['lon'][i],p['h'][i]/.3048,p['ve'][i],p['vn'][i],p['vz'][i])for i in indices(p,ts)])
def fit(q,mode,dt=4,fresh=False):
 fl,m,tr,tm=param(q);ts=times(dt)
 def obj(x):
  p=flight(ts,fl,m,x[0],x[1]*60+66000,mode)
  return (timing(p,B)-t.BTO_ARC_OBS_US[1:6])/29
 if fresh:tr,tm=186.,66840.
 lo=max(66300,start-opts[mode]+150)
 res=least_squares(obj,[tr,(tm-66000)/60],bounds=([174,(lo-66000)/60],[206,20]),max_nfev=40,diff_step=2e-5,ftol=1e-9)
 return res.x[0],res.x[1]*60+66000,res.nfev,res.success
if __name__=='__main__':
 import time
 ts=times(2);tick=time.time()
 for r in passed[:3]:
  p=flight(ts,*param(r),'center')
  print('initial',timing(p,B)-t.BTO_ARC_OBS_US[1:6],timing(p,early)-[12500,12480])
  print(fit(r,'center'))
 print('secs',time.time()-tick)
