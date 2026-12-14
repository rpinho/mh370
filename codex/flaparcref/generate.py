from core import *
import csv
from scipy.optimize import minimize_scalar
from pyproj import Geod
geod=Geod(ellps='WGS84')
def geo(phi,lon,lat,x):return geod.inv(lon,phi,x,lat)[2]*.001
def offset(lat,lon,spec):
 def fun(a):return geo(lat,lon,a,solve(a,**spec))
 r=minimize_scalar(fun,bounds=(lat-1,lat+1),method='bounded',options=dict(xatol=1e-10))
 assert r.success and abs(r.x-lat)<.95
 return m.copysign(r.fun,solve(lat,**spec)-lon)
def output(k,rows):
 with open(k+'.csv','w')as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
  w.writeheader()
  for row in rows:w.writerow({key:round(val,9)if type(val) is float else val for key,val in row.items()})
def row(lat,h):
 lon=solve(lat,h);lon2=solve(lat,h,sat(T2),R2)
 assert abs(predicted(lat,lon,h)-R1)<1e-7 and abs(predicted(lat,lon2,h,T2)-R2)<1e-7
 delta=R2-predicted(lat,lon,h,T2)
 cols=dict(lat_deg=lat,height_km=h,request_lon_deg=lon,ack_lon_deg=lon2,same_lla_ack_residual_us=delta,min_speed_exact_3D_kmh=abs(delta)*C/2/(T2-T1)*3600)
 for name,t,b,sd in [('request',T1,R1,63),('ack',T2,R2,43)]:
  for sign,direction in [(-1,'minus'),(1,'plus')]:
   cols[name+'_'+direction+'_lon_deg']=solve(lat,h,sat(t),b+sign*sd)
 return cols
def sensitivity(lat,h):
 lon=solve(lat,h)
 data=dict(lat_deg=lat,height_km=h)
 t=T1/600
 linear=tuple(x+(y-x)*t for x,y in zip(p0,p1))
 tangent=tuple(x+(T1-600)*v for x,v in zip(p1,v1))
 cases={'sea':dict(h=0),'h12':dict(h=12),'req_minus63':dict(timing=R1-63),'req_plus63':dict(timing=R1+63),'ack':dict(s=sat(T2),timing=R2),'ack_clock':dict(s=sat(T2),timing=49660-4*7812.5),'delta10us':dict(timing=R1+10),'linear':dict(s=linear),'tangent':dict(s=tangent),'nearest_state':dict(s=p1),'shift_500ms':dict(s=sat(T1-.5))}
 for label,spec in cases.items():
  if 'h'not in spec:spec['h']=h
  x=solve(lat,**spec)
  data[label+'_same_lat_km']=m.copysign(geo(lat,lon,lat,x),x-lon)
  data[label+'_cross_km']=0. if x==lon else offset(lat,lon,spec)
 return data
if __name__=='__main__':
 grid=[(-i*.5,h)for i in range(50,81)for h in [0,4,10,12]]
 data=[row(*x)for x in grid]
 sens=[sensitivity(*x)for x in grid]
 output('arc',data);output('sensitivity',sens)
 for group in [data,sens]:
  for k in group[0]:
   vals=[r[k]for r in group]
   print(k,round(min(vals),6),round(max(vals),6))
