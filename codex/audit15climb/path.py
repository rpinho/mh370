from base import *
from functools import lru_cache
traces={k.split('_')[1]:v for k,v in json.load(open('tracks.json')).items() if k.startswith('smooth')}
log=list(csv.DictReader(open('measurements.csv')))
etime=start+np.array([float(x['seconds'])for x in log])
et=np.array([float(x['raw_us'])+float(x['adjust_us'])for x in log])
ef=np.array([float(x['freq_Hz'])for x in log])
link=start+354.
change=t.hms_to_sec(19,25,0)
def blend(ts,a,dt):
 u=np.clip((ts-a)/dt,0.,1.)
 return u*u*(3-2*u),6*u*(1-u)/dt
def turn(ts,a,d,rate,stop=np.inf):
 # A trapezoidal rate profile. When the hold clock cuts a turn short, ramp out by the deadline.
 ramp=min(8.,abs(d)/rate)
 length=min(abs(d)/rate+ramp,stop-a)
 if length<=0:return 0.,0.,a
 cut=min(ramp,length/2)
 v=np.clip(ts-a,0.,length)
 y=np.minimum(v,length-v)
 z=np.where(y<cut,y*y/(2*cut),y-cut/2)
 inc=np.sign(d)*rate*np.where(v<length/2,z,length-cut-z)
 return inc,np.sign(d)*rate*(length-cut),a+length
def hold(ts,d,rate):
 h,minute,s=map(float,d['hold_start_utc'][3:-1].split(':'))
 ent=h*3600+minute*60+s
 endhold=ent+d['hold_dur_min']*60
 current=d['pre_track_deg']
 course=np.full_like(ts,current,dtype=float)
 a=ent;delta=d['hold_axis_deg']-current
 while a<endhold:
  inc,angle,b=turn(ts,a,delta,rate,endhold)
  course+=inc;current+=angle
  a=b+d['straight_leg_min']*60.
  delta=180.
  assert d['turn_dir']=='CW_right'
 diff=(d['steer_deg']-current+180)%360-180
 inc,angle,finish=turn(ts,endhold,diff,rate)
 course+=inc
 assert finish<change
 return course,ent,finish
def integrate(ts,h,m,vz,track,y0,x0,prior=None):
 px=pres(h);s,c=np.sin(np.radians(track)),np.cos(np.radians(track))
 ii=(ts-atm._t0)/atm._dt
 ip=np.interp(np.log(px/100.),atm.log_p,np.arange(len(atm.log_p)))
 y=np.full_like(ts,y0);x=np.full_like(ts,x0)
 def f(u):return cum(u,ts,initial=0.)
 if prior:
  kt,w=prior
  stop=int(np.searchsorted(ts,link));grid=np.insert(ts,stop,link)
  take=np.arange(len(ts))+(np.arange(len(ts))>stop)
  def mixed(v,r):return cum(np.r_[v[:stop+1]/r[:stop+1],v[stop:]/R],grid,initial=0.)[take]
 for loop in range(20):
  U,V,T=[map_coordinates(arr,[ii,ip,(y-atm._lat0)/atm._dlat,(x-atm._lon0)/atm._dlon],order=1,mode='nearest')for arr in (atm.uwnd,atm.vwnd,atm.air)]
  sound=np.sqrt(GAMMA_AIR*R_AIR*T)
  gs=U*s+V*c+np.sqrt((m*sound)**2-vz**2-(U*c-V*s)**2)
  if prior:gs=(1-w)*kt*K+w*gs
  ve=gs*s;vn=gs*c
  if prior:
   den=1-.0066943799901413165*np.sin(np.radians(y))**2
   la=y0+np.degrees(mixed(vn,6378137*(1-.0066943799901413165)/den**1.5+h))
   lo=x0+np.degrees(mixed(ve/np.cos(np.radians(la)),6378137/np.sqrt(den)+h))
  else:
   la=y0+np.degrees(f(vn)/R)
   lo=x0+np.degrees(f(ve/np.cos(np.radians(la)))/R)
  err=max(np.max(abs(la-y)),np.max(abs(lo-x)))
  y,x=la,lo
  if err<1e-10:break
 assert err<1e-10 and y.min()>-50 and y.max()<15 and x.min()>70 and x.max()<125
 tas=np.sqrt((ve-U)**2+(vn-V)**2+vz**2)
 mach=tas/sound
 return dict(ts=ts,h=h,vz=vz,ve=ve,vn=vn,m=mach,lat=y,lon=x,u=U,v=V,T=T,tas=tas,qS=.5*GAMMA_AIR*px*mach**2*DEFAULT_B777.wing_area_m2)
@lru_cache(None)
def prefix(tag,rate,dt,mode):
 d=traces[tag]
 ts=np.unique(np.r_[np.arange(start,change,dt),link,etime,events[events<=change],change])
 course,ent,finish=hold(ts,d,rate)
 if mode=='original':
  a,v=blend(ts,ent-180.,180.)
  h=30.48*(350+(d['cruise_fl']-350)*a)
  m=.84+(d['cruise_mach']-.84)*a
  vz=30.48*(d['cruise_fl']-350)*v
  p=integrate(ts,h,m,vz,course,6.5,96.5)
 else:
  from alternative import alt
  p=alt(ts,d,mode,course,ent)
 return p
def tail(tag,rate,mode,dt,fl,mach,steer,dur=900.,delay=0.):
 p=prefix(tag,rate,dt,mode)
 d=traces[tag]
 a=change+delay
 ts=np.unique(np.r_[np.arange(change,a+dur,dt*2),np.arange(a+dur,anchor+60,dt*15),events[events>=change],change+120.])
 w,v=blend(ts,a,dur)
 h=30.48*(d['cruise_fl']+(fl-d['cruise_fl'])*w)
 m=d['cruise_mach']+(mach-d['cruise_mach'])*w
 vz=30.48*(fl-d['cruise_fl'])*v
 s,_=blend(ts,change,120.)
 track=d['steer_deg']+(steer-d['steer_deg'])*s
 return integrate(ts,h,m,vz,track,p['lat'][-1],p['lon'][-1])
def route(*args):
 tag,rate,mode,dt=args[:4];p=prefix(tag,rate,dt,mode)
 z=tail(*args)
 return {k:np.r_[p[k][:-1],z[k]]for k in p}
def fit(tag,rate,mode,dt,fl,dur=900.,delay=0.):
 def eval(x):
  p=tail(tag,rate,mode,dt,fl,x[0],x[1],dur,delay)
  return (timing(p,B)-t.BTO_ARC_OBS_US[1:6])/29.
 r=least_squares(eval,[.82,182.],bounds=([.78,175.],[.86,190.]),diff_step=1e-6,ftol=1e-11,max_nfev=60)
 assert r.success
 return r.x
if __name__=='__main__':
 for tag,d in traces.items():
  p=prefix(tag,.96,1.,'original')
  print(tag,'early',np.round(timing(p,etime)-et,1),'call',rms(freq(p,phone)-obs))
  print(fit(tag,.96,'original',1.,390))
