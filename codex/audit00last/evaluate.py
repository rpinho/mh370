from path import *
def fuel(p,stop=anchor,scale=1.):
 cut=slice(indices(p,link),indices(p,stop)+1)
 tt,ve,vn,vz,V,U,W,m,qs,T,h=[p[k][cut]for k in 'ts ve vn vz tas u v m qS T h'.split()]
 acc=np.gradient(np.array([ve,vn,vz]),tt,axis=1)
 acc[2]+=G0
 tan=np.sum(np.array([ve-U,vn-W,vz])*acc,axis=0)/V
 n2=np.sum(acc*acc,axis=0)-tan**2
 bank=np.degrees(np.arctan2(abs(acc[0]*(vn-W)-acc[1]*(ve-U))/V,acc[2]-tan*vz/V))
 b=DEFAULT_B777
 def rev(r):return -cum(r[...,::-1],tt[::-1],initial=0.)[...,::-1]
 def need(trap):
  m0=b.zfw_kg+trap
  mass=m0+1.8*(tt[-1]-tt)
  for _ in range(14):
   cl=mass*np.sqrt(n2)/qs
   cd=b.cd0+b.k_induced*cl**2+b.cdw_coeff*np.maximum(m-b.mdd_ref+b.mdd_cl_slope*(cl-.45),0)**4
   thrust=qs*cd+mass*tan
   assert thrust.min()>0.
   flow=thrust*b.sfc_ref_kg_ns*(1+b.sfc_mach_slope*(m-.84))*np.sqrt(T/b.t_ref_k)*b.age_factor*scale
   new=m0+rev(flow)
   if abs(mass-new).max()<1.e-7:return F-trap-(new[0]-m0),thrust/1000
   mass=new
  raise ArithmeticError
 polar,th=need(500)
 free,_=need(0)
 mult=np.sqrt(T/np.maximum(216.65,288.15-.0065*h))
 rate,out=gridrates(h/30.48,V/K/mult)
 rate=rate*mult/3600
 q=rev(rate)
 for _ in range(14):
  d=qs/(G0*Z*np.exp(L*q))
  factor=(.034*d+.051*n2/G0**2/d+tan/G0)/(.034*d+.051/d)
  assert np.min(factor)>.1
  new=rev(rate*factor*scale)
  if abs(new-q).max()<1e-10:break
  q=new
 else:raise ArithmeticError
 req=Z*np.expm1(L*new[:,0])
 return dict(polar500=polar,polar=free,curve=F-req[0],linear=F-req[1],distance=F-req[2],clip=F-req[3],off_min=rev(out)[0]/60,bank=bank.max(),max_kn=th.max(),climb_kn=th[tt>=change].max(),min_kn=th.min(),vertical_fpm=max(vz)*60/.3048)
def assess(tag,rate,mode,dt,fl,mach,steer,dur=900.,delay=0.):
 p=route(tag,rate,mode,dt,fl,mach,steer,dur,delay)
 i=indices(p,anchor)
 err=timing(p,B)-t.BTO_ARC_OBS_US[1:6]
 bf=freq(p,t.BFO_CRUISE_TIMES_SEC)-t.BFO_CRUISE_OBS_HZ
 call=freq(p,phone)-obs
 last=terminal(p)
 result=dict(tag=tag,rate=rate,mode=mode,fl=fl,mach=mach,steer=steer,dur=dur,delay=delay,lat=p['lat'][i],lon=p['lon'][i],rms26=rms(err),later=rms(bf[1:]),call=rms(call),status=rms(call[status]),shape=np.std(call),avg=np.mean(call),peak7=max(abs(v)for v in last.values()),best7=min(abs(v)for v in last.values()),**fuel(p))
 for name,values in [('t',timing(p,etime)-et),('f',freq(p,etime)-ef),('arc',err),('bfo',bf)]:
  result.update({name+str(k):v for k,v in enumerate(values)})
 return result|last
def batch(mode,rates,dt=1.,settings=[(900.,0.)]):
 out=[]
 for tag,d in traces.items():
  for rate in rates:
   for dur,delay in settings:
    for fl in [d['cruise_fl'],350.,370.,380.,390.,400.]:
     for kind in ['fixed','refit']:
      if kind=='fixed':m,s=d['cruise_mach'],d['steer_deg']
      else:m,s=fit(tag,rate,mode,dt*2,fl,dur,delay)
      out.append(dict(kind=kind,**assess(tag,rate,mode,dt,fl,m,s,dur,delay)))
  print(tag,mode,len(out),flush=True)
 return out
if __name__=='__main__':
 data=batch('original',[.96])
 wr('primary',data)
 for r in data:
  if r['kind']=='refit' or r['fl']<350:
   print(r['tag'],r['kind'],*np.round([r[k]for k in ['fl','mach','rms26','later','peak7','polar500','polar','curve','climb_kn','bank','lat']],3))
