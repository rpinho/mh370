from route import *
def rms(q):return np.mean(np.square(q))**.5
def fuel(p,stop,scale=1.,motion=True):
 b=DEFAULT_B777
 # In local east, north, up axes. Resolve acceleration plus gravity parallel and perpendicular to air velocity.
 s=slice(indices(p,t.BTO_ARC_TIMES_SEC[0]),indices(p,stop)+1);tt=p['ts'][s]
 ve,vn,vz,tas,u,v,m,qs,T=[p[k][s]for k in 've vn vz tas u v m qS T'.split()]
 ax,ay,az=[np.gradient(q,tt)for q in (ve,vn,vz)]
 az+=G0
 tx,ty,tz=(ve-u)/tas,(vn-v)/tas,vz/tas
 along=ax*tx+ay*ty+az*tz
 normal=np.sqrt(np.maximum(0,ax*ax+ay*ay+az*az-along*along))
 bank=np.degrees(np.arctan2(abs(ax*ty-ay*tx),az-along*tz))
 if not motion:normal=G0;along=0.
 sfc=b.sfc_ref_kg_ns*(1+b.sfc_mach_slope*(m-.84))*np.sqrt(T/b.t_ref_k)*b.age_factor*scale
 base=b.zfw_kg+b.unusable_fuel_kg
 mass=base+1.8*(tt[-1]-tt)
 for iteration in range(12):
  cl=mass*normal/qs
  cd=b.cd0+b.k_induced*cl**2+b.cdw_coeff*np.maximum(m-b.mdd_ref+b.mdd_cl_slope*(cl-.45),0)**4
  thrust=qs*cd+mass*along
  flow=np.maximum(thrust,0)*sfc
  new=base-cum(flow[::-1],tt[::-1],initial=0.)[::-1]
  err=max(abs(new-mass).max(),0.)
  mass=new
  if err<1e-6:break
 assert err<1e-6
 return mass[0]-base,bank.max(),thrust.min()/1e3,thrust.max()/1e3
def terminal(p):
 # Terminal displacement sensitivity only. Independent horizontal and height factors, no active engines simulated.
 i=indices(p,anchor);dt=end-anchor
 qs={}
 for r in [.8,1.]:
  la=p['lat'][i]+np.degrees(p['vn'][i]*dt*r/R)
  lo=p['lon'][i]+np.degrees(p['ve'][i]*dt*r/R/np.cos(np.radians(.5*(la+p['lat'][i]))))
  for h in [.5,.95]:
   qs['arc7_'+str(int(100*r))+'_'+str(int(100*h))]=t.predict_bto_us(end,la,lo,h*p['h'][i]/.3048)-t.BTO_ARC_OBS_US[-1]
 return qs
def diagnostics(j,mode,kind,tr,turn,dt,records=passed):
 r=records[j];fl,m,_,_=param(r);ts=times(dt)
 p=flight(ts,fl,m,tr,turn,mode)
 need,bank,tmin,tmax=fuel(p,anchor)
 ci=indices(p,anchor)
 early_err=timing(p,early)-[12500,12480]
 first=freq(p,phone)-obs
 tt=timing(p,B)-t.BTO_ARC_OBS_US[1:6]
 freqerr=freq(p,t.BFO_CRUISE_TIMES_SEC)-t.BFO_CRUISE_OBS_HZ
 q=dict(id=j,mode=mode,kind=kind,fl=fl,mach=m,steer=tr,turn=turn,turn_end_to_call=phone[0]-turn-80,
  lat_at_stop=p['lat'][ci],lon_at_stop=p['lon'][ci],bank_max=bank,min_thrust_kn=tmin,max_thrust_kn=tmax,
  req=need,req_early=fuel(p,anchor-60)[0],req_late=fuel(p,anchor+60)[0],req_level=fuel(p,anchor,motion=False)[0],
  req_less=fuel(p,anchor,.97)[0],req_more=fuel(p,anchor,1.03)[0],rms26=rms(tt),
  bfo_7=rms(freqerr),bfo_later=rms(freqerr[1:]),call_51=rms(first),call_6=rms(first[status]),call_offset=first.mean(),call_shape=np.std(first),
  bto_28a=early_err[0],bto_28b=early_err[1],bfo_28a=freq(p,early)[0]-144,bfo_28b=freq(p,early)[1]-143)
 q.update({f'arc{i+2}':v for i,v in enumerate(tt)})
 q.update(terminal(p))
 return q
def allcases():
 for r in csv.DictReader(open('refits.csv')):
  j=int(r['id']);_,_,tr,tm=param(passed[j])
  yield j,r['mode'],'fixed',tr,tm
  yield j,r['mode'],'refit',float(r['steer']),float(r['turn'])
if __name__=='__main__':
 out=[diagnostics(*args,dt=2.)for args in allcases()]
 wr('diagnostics',out)
