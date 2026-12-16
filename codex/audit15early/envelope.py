"""Necessary range test based on a conservative spherical reachable disc centered at hold entry."""
from geometry import *
import itertools
from b777_fuel import isa_atmosphere
from trajectory_bto import GES_PERTH_ECEF_KM,C_LIGHT_KM_S
R=1000*R_EARTH_MEAN_KM
def breakpoints(lo,hi,knots):
 return sorted(set([lo,hi]+[v for v in knots if lo<v<hi]))
def upper(d,p,arrival,tick,step=30,mach0=.84):
 # Work backward from the fixed hold entry. Cover every possible heading and wind direction.
 def profile(t):
  x=np.clip(1+(t-arrival)/180,0,1)
  f=x*x*(3-2*x)
  return 350+(d['cruise_fl']-350)*f,mach0+(d["cruise_mach"]-mach0)*f
 split=brentq(lambda f:isa_atmosphere(f*100)[0]-25000.,300,350)
 radius=0.
 b=arrival
 while b>tick:
  a=max(tick,b-step)
  # On each slice, provisional enlargement at 400 m/s. Supremum inside must be smaller.
  da=np.degrees((radius+400*(b-a))/R)
  dy=p[0]-da,p[0]+da
  dl=da/math.cos(math.radians(max(map(abs,dy))))
  dx=p[1]-dl,p[1]+dl
  assert atm.lat.min()<dy[0]<=dy[1]<atm.lat.max() and atm.lon.min()<dx[0]<=dx[1]<atm.lon.max()
  low=profile(b)[0];high,mach=profile(a)
  assert 320<=low<=high<=350 and atm.t_sec[1]<a<b<atm.t_sec[2]
  # The interpolation is multilinear in time, lat, lon and log pressure within each cell.
  values=np.array([atm.sample(t,z,y,x)[:3] for t,z,y,x in itertools.product((a,b),breakpoints(low,high,[split]),breakpoints(*dy,atm.lat),breakpoints(*dx,atm.lon))])
  vel=mach*math.sqrt(GAMMA_AIR*R_AIR*max(values[:,2]))+max(np.hypot(values[:,0],values[:,1]))
  assert vel<400
  radius+=(vel+1.e-6)*(b-a)
  b=a
 return radius
def boundary(p,r,j,n=16384):
 # At constant latitude the slant range increases with east longitude here, so the maximum lies on the edge.
 phi,lam=np.radians(p)
 t=np.arange(n)*2*np.pi/n
 y=np.arcsin(np.sin(phi)*np.cos(r/R)+np.cos(phi)*np.sin(r/R)*np.cos(t))
 x=lam+np.arctan2(np.sin(t)*np.sin(r/R)*np.cos(phi),np.cos(r/R)-np.sin(phi)*np.sin(y))
 sat,_=SAT_EPHEM.pos_vel_km(times[j])
 assert np.min(x)>np.arctan2(sat[1],sat[0]) and np.max(x)<np.pi
 ranges=early.length(early.xyz(np.degrees(x),np.degrees(y),35000*.3048)-1000*sat)
 values=2e6*(ranges/1000+np.linalg.norm(sat-GES_PERTH_ECEF_KM))/C_LIGHT_KM_S-495679.
 k=np.argmax(values)
 assert abs(values[k]-predict_bto_us(times[j],np.degrees(y[k]),np.degrees(x[k]),35000))<1e-7
 # Azimuth grid padding. Arc <= pi*r/n, factor 1.02 covers mapping from spherical surface to WGS84 + height.
 pad=1.02*2e6/early.C*math.pi*r/n
 return float(max(values)+pad),pad
def test_one(tag,d,shift,km,angle,mode,step=30):
 t,p=prehold(d,shift)
 tj,pj=prehold(d,shift,2)
 assert abs(tj-t)<1e-7 and np.linalg.norm(p-pj)<2e-7
 rows=[]
 for j in [5,7]:
  radius=upper(d,p,t,times[j],step)
  # Additional metre for integration tolerance.
  top,pad=boundary(p,radius+1,j)
  rows.append(dict(tag=tag,mode=mode,km=km,angle=angle,utc=measure[j]['clock'],arrival=t,lat=p[0],lon=p[1],radius_km=radius/1000,speed_bound_kt=radius/(t-times[j])/early.k,max_bto=top,pad=pad,required_tolerance=early.obs[j]-top,excess_over_29=early.obs[j]-top-29))
 return rows
if __name__=='__main__':
 a=[]
 for r in controls:
  a.extend(test_one(tag,tracks[tag],float(r['entry_delay']),r['km'],r['angle'],'image'))
 for k,d in tracks.items():a.extend(test_one(k,d,0,None,None,'fixed'))
 save('bounds',a)
 for r in a[:2]+a[-12:]:print(r['tag'],r['utc'],*[round(r[k],3) for k in ['speed_bound_kt','max_bto','required_tolerance','excess_over_29']])
 for j in (5,7):
  z=[r['required_tolerance']for r in a[:50]if r['utc']==measure[j]['clock']]
  print('25',min(z),max(z))
 for step in [5,15,60]:
  print('step',step,[round(r['required_tolerance'],3)for r in test_one(tag,tracks[tag],float(controls[0]['entry_delay']),0,0,'image',step)])
