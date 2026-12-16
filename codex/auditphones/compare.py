import csv,math,json
d=json.load(open('pairs.json'))
def absorption(hz):
 f=hz/1000
 T,S,D,pH=4.,35.,1000.,8.
 c=1412+3.21*T+1.19*S+.0167*D
 f1=2.8*10**(4-1245/(T+273))
 f2=8.17*10**(8-1990/(T+273))
 boron=8.86/c*10**(.78*pH-5)*f1/(f1*f1+f*f)
 mg=21.44*S/c*(1+.025*T)*(1-1.37e-4*D+6.2e-9*D**2)*f2/(f2*f2+f*f)
 water=(4.937e-4-2.59e-5*T+9.11e-7*T**2-1.5e-8*T**3)*(1-3.83e-5*D+4.9e-10*D**2)
 return f*f*(boron+mg+water)
def thorp(hz):
 f2=(hz/1000)**2
 return .11*f2/(1+f2)+44*f2/(4100+f2)+2.75e-4*f2+.003
rows=[]
for target,st in d['cells'].items():
 h,s=st['HA01'],st['SWAMS_T']
 assert h['gain']==s['gain']
 for hz in [10,20]:
  f=str(hz)+'Hz'
  nh,ns=[d['weather'][station]['noise_by_freq'][f]for station in ('HA01','SWAMS_T')]
  def gap(k):return nh[k]-ns[k]
  noise=gap('nl_adopted_dB');wind=gap('sea_state_wind_adjustment_dB')
  wenz=gap('nl_wenz_total_dB')
  for depth,key in [('10m','delta_snr_surface_10m_dB'),('1000m','delta_snr_implosion_1000m_dB')]:
   a,b=[q['frequencies'][f] for q in [h,s]]
   delta=b['reported'][key]
   assert abs(delta-(b['snr'][depth]-a['snr'][depth]))<1e-6
   x,y=[q['depths'][depth] for q in (a,b)]
   diff=x['tl_calibrated_dB']-y['tl_calibrated_dB']
   assert abs(diff+noise-delta)<.031
   for station,loss in [(h,x),(s,y)]:
    assert abs(station['range_km']*thorp(hz)-loss['thorp_loss_dB'])<.006
   adjust=(h['range_km']-s['range_km'])*(absorption(hz)-thorp(hz))
   rows.append(dict(target=target,hz=hz,depth=depth,noise=noise,wind=wind,wenz_noise=wenz,published=delta,equal_noise=delta-noise,wind_only=delta-noise+wind,wenz=delta-noise+wenz,fg=delta+adjust,fg_equal=delta-noise+adjust,fg_wenz=delta-noise+wenz+adjust,single_swams=delta-s['gain']))
with open('sensitivity.csv','w') as out:
 w=csv.DictWriter(out,fieldnames=rows[0]);w.writeheader()
 for r in rows:w.writerow({k:round(v,4) if isinstance(v,float) else v for k,v in r.items()})
print("Each pair records SWAMS wins, ties (within 0.03 dB). Order is Fork A surface, Diamantina surface, Fork A deep, Diamantina deep.")
for key in list(rows[0])[6:]:
 print(key,*[tuple(sum(predicate(r[key]) for r in rows if r["target"].startswith(t) and r["depth"]==dep) for predicate in [lambda z:z>.03,lambda z:abs(z)<=.03]) for dep in ['10m','1000m'] for t in ('MH','S')])
