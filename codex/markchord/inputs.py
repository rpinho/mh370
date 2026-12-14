import numpy as np, sys, types
from pathlib import Path
base=Path('<local>/agy_swarm_1213/mh370_piloted_maneuver_escape')
seed=Path('../../markgrid/src/seeds/s0_1.npz')
weather=base/'data/raw/ncep_r2_20140307_08.npz'
sys.modules['src']=types.ModuleType('src')
sys.modules['src'].__path__=[str(base/'src')]
from src import physics as ph, engines as en
atm=ph.NCEPAtmosphere(weather)
s=np.load(seed)
p=s['p']
la,lo=s['arc7_lat'],s['arc7_lon']
track,mach,fl0,fl1,ld,delta=p[:,2:].T
angle=np.deg2rad(track)
T=45
t=ph.MH370_OBS[-1].t_utc_hr
loss=(fl0-fl1)*30.48
w0=atm.query(t,fl0,la,lo)
v0=mach*np.sqrt(ph.GAMMA_AIR*ph.R_AIR*w0[2])
w=atm.query(t,fl1,la,lo)
v=.8*np.sqrt(ph.GAMMA_AIR*ph.R_AIR*w[2])
ve,vn=en._ground_velocity_from_track(v,angle,*w[:2])
da,do=en._lat_lon_rates(la,ve,vn)
lat1,lon1=la+T*da,lo+T*do
target=T*np.hypot(ve,vn)
w1=atm.query(t+T/3600,fl1,lat1,lon1)
v1=123.5/np.sqrt((atm.fl_to_hpa(fl1)/1013.25)*(288.15/w1[2]))
def stats(x):return np.round(np.percentile(x,[0,5,50,95,100]),4)
if __name__=='__main__':
 for k in ['la','lo','delta','loss','target','v0','v','v1','np.hypot(v,loss/T)','np.hypot(target,loss)/T','w[0]','w[1]','w0[0]','w0[1]','w1[0]','w1[1]']:
  print(k,stats(eval(k)))
 print(atm.p, atm.t,atm.lat[[0,-1]],atm.lon[[0,-1]])
 print(np.max(np.hypot(atm.u,atm.v)))

def vec(e,n,d):
 return np.column_stack((e,n,np.broadcast_to(d,la.shape)))
def velocity(tas,ang,wind,sink):
 e,n=en._ground_velocity_from_track(tas,ang,*wind[:2])
 return vec(e-wind[0],n-wind[1],sink)
def endpoints(mode='normal'):
 global w1
 vstart=velocity(v0,angle,w0,0.)
 wf=w1
 speed=v1
 sink=speed/ld
 ang=angle+np.deg2rad(delta)
 if mode=='midpoint':
  f=fl1*15/16
  wf=atm.query(t+T/3600,f,lat1,lon1)
  speed=123.5/np.sqrt((atm.fl_to_hpa(f)/1013.25)*(288.15/wf[2]))
  sink=speed/ld
 if mode=='noturn':ang=angle
 if mode=='fast':
  speed=v
  sink=v/ld
 if mode=='level':sink=0.
 if mode=='dive':vstart[:,2]=20.32
 return vstart,velocity(speed,ang,wf,sink)
def fl_knot(pressure):
 if pressure<226.321:
  return (11000-np.log(pressure/226.321)/.000157688)/30.48
 return (1-(pressure/1013.25)**(1/5.25588))/2.25577e-5/30.48
def winds(full=False):
 # Exact extrema in enclosing spacetime box by multi-affine interpolation.
 def knots(array,x):
  return [x-.25,x+.25,np.clip(array[np.searchsorted(array,x-.25)],x-.25,x+.25)]
 fs=[fl0,fl1]+[np.clip(fl_knot(p),fl1,fl0) for p in (200,250,300)]
 if full: fs=[np.full_like(fl0,x) for x in (0.,450.)]+[np.full_like(fl0,fl_knot(p)) for p in (200,250,300)]
 vals=np.array([atm.query(tm,f,x,y)[:2] for tm in (t,t+T/3600) for f in fs for x in knots(atm.lat,la) for y in knots(atm.lon,lo)])
 # use 0.001 m/s rounding allowance
 return vec(*vals.min(axis=0)-.001,0.),vec(*vals.max(axis=0)+.001,0.)
