# Independent kinematics, same satellite model. Constant Mach along a WGS84 horizontal path.
import numpy as np
import json,csv
from scipy.integrate import solve_ivp
from b777_fuel import RealAtmosphere2014
from src.physics import predict_bfo_components
atm=RealAtmosphere2014()
t0=67195.354
reports=list(csv.DictReader(open('data/call1_rx_bursts.csv')))
t=np.array([float(r['t_sec'])-t0 for r in reports])
obs=np.array([float(r['bfo_hz']) for r in reports])
spec=json.load(open('data/check.json'))
def run(track,omega,c):
 def kin(t,state):
  lat,lon,h=state
  u,v,T,_=atm.sample(t0+t,h/.3048/100,lat,lon)
  tr=track+omega*t
  vert=.00508*sum(ci*(t/30.5-1)**i for i,ci in enumerate(c))
  sn,cs=np.sin(np.radians(tr)),np.cos(np.radians(tr))
  gs=sn*u+cs*v+np.sqrt(.815**2*1.4*287.05*T-vert**2-(cs*u-sn*v)**2)
  return gs,tr,vert,gs*cs,gs*sn
 def change(t,state):
  lat,lon,h=state
  _,_,up,north,east=kin(t,state)
  phi=np.radians(lat)
  e2=6.69437999014e-3
  a=1-e2*np.sin(phi)**2
  m=6378137*(1-e2)/a**1.5
  n=6378137/np.sqrt(a)
  return np.degrees(north/(m+h)),np.degrees(east/(n+h)/np.cos(phi)),up
 r=solve_ivp(change,(0.,61.),[7.5,94.4,32800*.3048],t_eval=np.unique(t),max_step=.5,rtol=1e-10,atol=1e-11)
 assert r.success
 r.y=r.y[:,np.unique(t,return_inverse=True)[1]]
 gs,tr,vz,_,_=np.array([kin(x,point)for x,point in zip(t,r.y.T)]).T
 y=predict_bfo_components(t+t0,r.y[0],r.y[1],r.y[2]*.001,gs,tr,vz,149.17176454541558).bfo_total
 return y,r.y[:,-1]
def rms(a):return np.mean(a*a)**.5
fits=json.load(open('frozen.json'))
base,_=run(206.15,0,[0])
with open('variable.csv','w') as f:
 w=csv.writer(f)
 w.writerow('case model_rms max_diff rms shape net_ft end_lat end_lon'.split())
 for q,r in zip(spec,[x for x in fits if x['reference']==206.15 and x['degree']==2],strict=True):
  y,endpoint=run(q['track0_deg'],q['omega_deg_s'],r['coefficients'])
  row=[rms(y-base),max(abs(y-base)),rms(y-obs),rms((y-obs)-(y-obs).mean()),endpoint[2]/.3048-32800,*endpoint[:2]]
  w.writerow([r['case'],*row])
  print(r['case'],*np.round(row,4))
