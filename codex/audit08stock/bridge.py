import early as e
import route as model
from scores import *
from extend import grid
from scipy.ndimage import map_coordinates
from scipy.integrate import cumulative_trapezoid as cum
from b777_fuel import GAMMA_AIR,R_AIR
link=start+354
turnmin=link+80
info=next(csv.DictReader(open('connector.csv')))
duration=float(info['seconds']);bearing=float(info['middle_course'])
def smooth(a):
 x=np.clip(a,0,1);return x*x*(3-2*x)
def bridge(ts,fl,mach,track,turn,mode):
 assert turn>=turnmin-1e-5
 ts=np.unique(np.r_[ts,link,link+420,start+e.clock])
 k=ts-start
 a=smooth(k/duration);b=smooth((k-duration)/(354-2*duration));cc=smooth((k-(354-duration))/duration)
 angle=285+(bearing-285)*a+(296-bearing)*cc
 orig_gs=(516-18*(a*duration+b*(354-2*duration)+cc*duration)/354)*1852/3600
 u=np.clip((ts-link)/420,0,1);w=smooth(u)
 _,_,_,theta=schedule(ts,fl,mach,track+4,turn,'center')
 tr=theta+np.radians(angle-300)
 h=.3048*(29500+(100*fl-29500)*w)
 vz=.3048*(100*fl-29500)*6*u*(1-u)/420
 px=pres(h);c=np.cos(tr);s=np.sin(tr)
 ii=(ts-atm._t0)/atm._dt
 ip=np.interp(np.log(px/100),atm.log_p,np.arange(len(atm.log_p)))
 lat=np.full_like(ts,e.rad[1]);lon=np.full_like(ts,e.rad[0])
 stop=np.searchsorted(ts,link)
 def integral(a,b):
  return cum(np.r_[a[:stop+1],b[stop:]],np.insert(ts,stop,link),initial=0.)[np.arange(len(ts))+(np.arange(len(ts))>stop)]
 for loop in range(20):
  U,V,T=[map_coordinates(arr,[ii,ip,(lat-atm._lat0)/atm._dlat,(lon-atm._lon0)/atm._dlon],order=1,mode='nearest')for arr in (atm.uwnd,atm.vwnd,atm.air)]
  sound=np.sqrt(GAMMA_AIR*R_AIR*T)
  target=U*s+V*c+np.sqrt((mach*sound)**2-vz**2-(U*c-V*s)**2)
  gs=(1-w)*orig_gs+w*target
  ve=gs*s;vn=gs*c
  tas=np.sqrt((ve-U)**2+(vn-V)**2+vz**2)
  m=tas/sound
  den=1-e.e2*np.sin(np.radians(lat))**2
  la=e.rad[1]+np.degrees(integral(vn/(e.a*(1-e.e2)/den**1.5+h),vn/R))
  xl=ve/np.cos(np.radians(la))
  lo=e.rad[0]+np.degrees(integral(xl/(e.a/np.sqrt(den)+h),xl/R))
  err=max(np.max(abs(la-lat)),np.max(abs(lo-lon)))
  lat,lon=la,lo
  if err<1.e-9:break
 assert err<1e-9 and lat.min()>-50 and lat.max()<15 and lon.min()>70 and lon.max()<125
 return dict(ts=ts,lat=lat,lon=lon,h=h,vz=vz,ve=ve,vn=vn,gs=gs,m=m,qS=.5*GAMMA_AIR*px*m*m*DEFAULT_B777.wing_area_m2,tas=tas,u=U,v=V,T=T)
def bfit(r,dt):
 ts=times(dt)
 def fun(x):
  p=bridge(ts,r['fl_cmd'],r['mach_cmd'],x[0],x[1]*60+66000,'bridge')
  return (timing(p,B)-t.BTO_ARC_OBS_US[1:6])/29
 sol=least_squares(fun,[186.,14.],bounds=([174,(turnmin-66000)/60],[206,20]),max_nfev=40,diff_step=2e-5,ftol=1.e-9)
 return sol.x[0],sol.x[1]*60+66000,int(sol.success)
def evaluate(j,tr,tm,dt):
 from scores import diagnostics
 import scores
 prior=scores.flight
 scores.flight=bridge
 try:q=diagnostics(j,'bridge','fresh',tr,tm,dt,grid)
 finally:scores.flight=prior
 p=bridge(times(dt),q['fl'],q['mach'],tr,tm,'bridge')
 idx=indices(p,link)
 q.update(proxy_error_m=e.g.inv(p['lon'][idx],p['lat'][idx],*e.proxy)[2],min_mach=p['m'].min(),max_mach=p['m'].max())
 for label,resids in [('t',timing(p,start+e.clock)-e.obs),('f',freq(p,start+e.clock)-e.col('freq_Hz'))]:
  q.update({f'{label}{i}':val for i,val in enumerate(resids)})
 return q
if __name__=='__main__':
 block=[]
 for j,r in enumerate(grid):
  tr,tm,ok=bfit(r,4)
  q=evaluate(j,tr,tm,2);q['ok']=ok
  block.append(q)
  if j%65==64:print(j+1,flush=True)
 wr('bridge',block)
