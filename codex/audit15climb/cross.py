from edge import *
from scipy.integrate import solve_ivp
from b777_fuel import drag_polar
def scalar(q):
 d=traces[q['tag']]
 # Build piecewise quadratic commanded turns. Use a separate evaluation of scalar airspeed and geodesic rates.
 ent=sum(a*b for a,b in zip(map(float,d['hold_start_utc'][3:-1].split(':')),[3600,60,1]))
 release=ent+q['hold']*60
 tr=d['pre_track_deg']
 segments=[]
 when=ent
 def piece(delta,deadline):
  nonlocal when,tr
  delta=math.radians(delta)
  rate=math.radians(q['rate']);ramp=min(8.,abs(delta)/rate)
  length=min(abs(delta)/rate+ramp,deadline-when)
  ramp=min(length/2,ramp)
  signed=math.copysign(rate,delta)
  segments.append((when,length,ramp,signed))
  tr+=math.degrees(signed*(length-ramp))
  when+=length
 piece(d['hold_axis_deg']-tr,release)
 while when+d['straight_leg_min']*60<release:
  when+=d['straight_leg_min']*60
  piece(180,release)
 when=release;piece((d['steer_deg']-tr+180)%360-180,1.e6)
 assert when<path.change
 def state(tm,pos):
  curve=lambda u:max(0.,min(1.,u))**2*(3.-2*max(0.,min(1.,u)))
  t1=63.367745487
  a=curve((tm-start)/t1);b=curve((tm-start-t1)/(354-2*t1));c=curve((tm-link+t1)/t1)
  tr=285+34.9626012201*a-23.9626012201*c
  tr+=(d['pre_track_deg']-296)*curve((tm-link-15)/150)
  tr+=(q['steer']-d['steer_deg'])*curve((tm-path.change)/120)
  hd=math.radians(tr)
  for epoch,duration,ramp,signed in segments:
   u=tm-epoch
   if u<=0:break
   if u>=duration:hd+=signed*(duration-ramp)
   else:hd+=signed*(u**2-max(0.,u-ramp)**2-max(0.,u-duration+ramp)**2)/(2*ramp)
  rise=(tm-link-15)/420;cl=(tm-path.change-q['delay'])/q['dur']
  fl=295+(d['cruise_fl']-295)*curve(rise)+(q['fl']-d['cruise_fl'])*curve(cl)
  vv=30.48*6*((d['cruise_fl']-295)*max(0,rise*(1-rise))/420+(q['fl']-d['cruise_fl'])*max(0,cl*(1-cl))/q['dur'])
  u,v,T,_=atm.sample(tm,fl,*pos)
  m=d['cruise_mach']+(q['mach']-d['cruise_mach'])*curve(cl)
  sp=math.sqrt(m*m*GAMMA_AIR*R_AIR*T-vv**2)
  e,n,_=t._ground_vel_from_steering('const_true_track',math.degrees(hd),sp,u,v,0.)
  v0=(516-18*(a*t1+b*(354-2*t1)+c*t1)/354)*K
  gs=curve(rise)*math.hypot(e,n)+(1-curve(rise))*v0
  return gs*math.sin(hd),gs*math.cos(hd),vv,fl
 def ode(tm,pos):
  e,n,_,fl=state(tm,pos)
  co=math.cos(math.radians(pos[0]));latr=lonr=R
  if tm<link:
   den=1-.0066943799901413165*(1-co*co)
   latr=6378137*(1-.0066943799901413165)/den**1.5+30.48*fl
   lonr=6378137/den**.5+30.48*fl
  return math.degrees(n/latr),math.degrees(e/lonr/co)
 tm=np.unique(np.r_[B,ctime,phone,etime,t.BFO_CRUISE_TIMES_SEC,anchor])
 z=solve_ivp(ode,(start,anchor),(6.577,96.3423),method='DOP853',t_eval=tm,rtol=1.e-11,atol=1.e-11,max_step=12.)
 assert z.success
 bt=[];bf=[]
 for ep,pos in zip(tm,z.y.T):
  ve,vn,vz,fl=state(ep,pos)
  bt.append(t.predict_bto_us(ep,*pos,fl*100))
  bf.append(t.predict_bfo_hz(ep,*pos,fl*100,ve,vn,vz))
 return tm,np.array(bt),np.array(bf)
def forward(p,q):
 a=indices(p,link);b=indices(p,anchor)
 ts=p['ts'];v=np.stack([p['ve'],p['vn'],p['vz']])
 tangent=(v-np.array([p['u'],p['v'],ts*0]))/p['tas']
 force=np.gradient(v,ts,axis=1);force[2]+=G0
 n=np.linalg.norm(np.cross(tangent.T,force.T),axis=1)
 along=np.sum(tangent*force,axis=0)
 p0=DEFAULT_B777;m=p['m'];S=p['qS']
 sfc=p0.sfc_ref_kg_ns*p0.age_factor*(1+p0.sfc_mach_slope*(m-.84))*np.sqrt(p['T']/p0.t_ref_k)
 def flow(i,w):
  drag=drag_polar(n[i]*w/S[i],m[i])[0]
  return (drag*S[i]+w*along[i])*sfc[i]
 w=p0.zfw_kg+F-q['polar500']
 for i in range(a,b):
  dt=ts[i+1]-ts[i];f=flow(i,w)
  w-=dt*(f+flow(i+1,w-dt*f))/2
 return w-p0.zfw_kg-500
def stamp(utc):
 h,m,v=map(float,utc.split(':'))
 return h*3600+m*60+v
C=list(csv.DictReader(open('calls.csv')))
ctime=np.array([stamp(x['utc'])for x in C])
cobs=np.array([float(x['hz'])for x in C])
assert len(C)==80 and np.all(np.diff(ctime)>=0) and list(np.where(np.diff(ctime)==0)[0])==[16]
assert C[16]['channel']!=C[17]['channel']
np.testing.assert_allclose(ctime[:51],phone,atol=1.e-7,rtol=0)
np.testing.assert_array_equal(cobs[:51],obs)
def check(q):
 label=addcase(q['family'],q['hold'])
 args=(label,q['rate'],'early',.25,q['fl'],q['mach'],q['steer'],q['dur'],q['delay'])
 p=route(*args);z=assess(*args)
 tm,bt,bf=scalar(q)
 ind=np.searchsorted(tm,ctime)
 assert np.all(tm[ind]==ctime)
 errors=bf[ind]-cobs
 sel=np.isin(tm,np.unique(np.r_[B,etime,phone,t.BFO_CRUISE_TIMES_SEC,anchor]))
 exact_t=timing(p,tm[sel]);exact_f=freq(p,tm[sel])
 result=dict(id=q['id'],limit=q['limit'],us=max(abs(bt[sel]-exact_t)),hz=max(abs(bf[sel]-exact_f)),forward=forward(p,z),rms26=z['rms26'],peak7=z['peak7'],polar500=z['polar500'],curve=z['curve'],delta_polar=z['polar500']-q['polar500'],delta_curve=z['curve']-q['curve'],bank=z['bank'],all80=max(abs(errors)),late_bias=np.mean(errors[51:]),late_shape=np.std(errors[51:]),late_rms=rms(errors[51:]),first_rms=rms(errors[:51]),earliest_max=max(abs(errors[:51])),late_max=max(abs(errors[51:])),lower=-7-errors.min(),upper=7-errors.max())
 details=[dict(id=q['id'],limit=q['limit'],**r,residual=err) for r,err in zip(C,errors)]
 return result,details
if __name__=='__main__':
 setclock()
 checks=[];details=[]
 for q in read('boundary'):
  if q['passes']and (q['polar500']>=0 or q['limit']==30):
   x,r=check(q)
   print(x['id'],*np.round([x[k]for k in ('us','hz','forward','rms26','peak7','polar500','curve','bank','first_rms','late_rms','all80','lower','upper')],5),flush=True)
   checks.append(x);details.extend(r)
   prefix.cache_clear()
 wr('checks',checks);wr('calls80',details)
