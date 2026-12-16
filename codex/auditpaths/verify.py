"""Solve the inverse by shooting Vincenty direct from the source to HA08S. No pyproj calls."""
import numpy as np, netCDF4 as nc,csv,json
from scipy.optimize import root,minimize_scalar
from numpy import sin,cos,arctan2,sqrt,arctan,tan,radians,degrees
def forward(y,x,az,length):
 a=6378137.;f=1/298.257223563;b=a*(1-f)
 u=arctan((1-f)*tan(radians(y)));p=radians(az)
 s1=arctan2(tan(u),cos(p));sa=cos(u)*sin(p);k=1-sa**2
 h=k*(a*a-b*b)/(b*b)
 A=1+h/16384*(4096+h*(-768+h*(320-175*h)))
 B=h/1024*(256+h*(-128+h*(74-47*h)))
 t=length/(b*A);s=t
 for _ in range(6):
  m=cos(2*s1+s)
  s=t+B*sin(s)*(m+B/4*(cos(s)*(-1+2*m*m)-B/6*m*(-3+4*sin(s)**2)*(-3+4*m*m)))
 v=sin(u)*sin(s)-cos(u)*cos(s)*cos(p)
 phi=arctan2(sin(u)*cos(s)+cos(u)*sin(s)*cos(p),(1-f)*sqrt(sa*sa+v*v))
 lam=arctan2(sin(s)*sin(p),cos(u)*cos(s)-sin(u)*sin(s)*cos(p))
 C=f/16*k*(4+f*(4-3*k))
 L=lam-(1-C)*f*sa*(s+C*sin(s)*(m+C*cos(s)*(-1+2*m*m)))
 return degrees(phi),x+degrees(L)
def inverse(y,x,y2,x2,guess):
 def err(v):return np.array(forward(y,x,v[0],v[1]*1000))-[y2,x2]
 q=root(err,guess,tol=1e-11);assert max(abs(err(q.x)))<1e-8
 return q.x
station=json.load(open('stations.json'))['HA08S']
jobs={j['id']:j for j in map(json.loads,open('agy_targets_v2.jsonl'))}
for h in csv.DictReader(open('closest.csv')):
 j=jobs[h['path']];y,x=j['lat'],j['lon']
 az,km=inverse(y,x,station['lat'],station['lon'],[-40,j['dist_km']]);assert abs(km-j['dist_km'])<1.e-5
 with nc.Dataset('tiles/hi_'+j['name']+'sill.nc')as ds:
  nx,ny=map(int,ds['dimension'][:]);z=-np.asarray(ds['z'][:],float).reshape(ny,nx)
  x0,x1=ds['x_range'][:];y0,y1=ds['y_range'][:]
 r=np.arange(0,km*1000,5.);Y,X=forward(y,x,az,r)
 valid=(Y>y0)&(Y<y1)&(X>x0)&(X<x1)
 def sample(R):
  la,lo=forward(y,x,az,R)
  u=(y1-la)/(y1-y0)*(ny-1);v=(lo-x0)/(x1-x0)*(nx-1)
  i=u.astype(int);l=v.astype(int);u-=i;v-=l
  return (1-u)*((1-v)*z[i,l]+v*z[i,l+1])+u*((1-v)*z[i+1,l]+v*z[i+1,l+1])
 rr=r[valid];d=rr[np.nanargmin(sample(rr))];floor=sample(np.arange(d-6,d+6,.01)).min()
 i,l=np.unravel_index(np.nanargmin(z),z.shape);ys, xs=y1-(y1-y0)*i/(ny-1),x0+(x1-x0)*l/(nx-1)
 print(ys,xs,z[i,l]);ix=np.argmin((Y-ys)**2+((X-xs)*cos(radians(ys)))**2)
 q=forward(y,x,az,r[ix]);angle=degrees(arctan2((xs-q[1])*cos(radians(ys)),ys-q[0]))
 delta=minimize_scalar(lambda rr:inverse(*forward(y,x,az,rr),ys,xs,[angle,15.])[1],bounds=(r[ix]-500,r[ix]+500),method="bounded").fun
 print(h['path'],floor,delta*1000)
 assert abs(delta*1000-float(h['offset_m']))<.2 and abs(floor-float(h['tile_path_depth']))<.1
