import early as e
from base import *
def schedule(ts,fl,mach,track,turn,mode):
 s=np.clip(ts-turn+80,0,160);w=np.minimum(s,160-s)
 prog=np.where(w<15,w*w/30,w-7.5)/145
 trk=300+(track-300)*np.where(s<=80,prog,1-prog)
 u=np.clip((ts-turn-0+150)/300,0,1)
 a=u*u*(3-2*u);h=35000*.3048+(fl-350)*30.48*a
 vz=6*u*(1-u)*(fl-350)*30.48/300
 return .84+a*(mach-.84),h,vz,np.radians(trk)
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
