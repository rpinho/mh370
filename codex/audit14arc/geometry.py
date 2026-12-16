from rank import *
from scipy.spatial import cKDTree
from pyproj import Transformer
from scipy.optimize import minimize_scalar
x,y=np.loadtxt('arc.csv',delimiter=',').T
assert len(y)==155 and np.all(np.diff(y)>0)
ref=lambda a:np.interp(a,y,x)
dy=np.linspace(y.min(),y.max(),16000);dx=ref(dy)
R=6371.0088;D=np.pi/180.;N=1.852
def xyz(a,b):
 a,b=np.broadcast_arrays(np.radians(a),np.radians(b))
 return np.stack([np.cos(a)*np.cos(b),np.cos(a)*np.sin(b),np.sin(a)],axis=-1)
tree=cKDTree(xyz(dy,dx));sat=xyz(1.58,64.53)
def sgn(a,b):
 v=xyz(a,b)
 dist,j=tree.query(v)
 inside=np.sum(v*sat,axis=-1)>np.sum(tree.data[j]*sat,axis=-1)
 return np.where(inside,-1,1)*2*np.arcsin(dist/2)*R/N
stamp=tr.BTO_ARC_TIMES_SEC[-1]
def bto(a,b,h,time=stamp):
 pos=tr.SAT_EPHEM.pos_vel_km(time)[0]
 v=tr.geodetic_to_ecef_km(*np.broadcast_arrays(a,b,h*.0003048))
 return (np.linalg.norm(pos-tr.GES_PERTH_ECEF_KM)+np.linalg.norm(v.T-pos,axis=-1).T)*2e6/tr.C_LIGHT_KM_S+tr.NOMINAL_BTO_BIAS_US-18400.
def curve(a,h,time=stamp,delta=0.):
 # Solve the range analytically using the horizontal projection of the ECEF vectors.
 pos=tr.SAT_EPHEM.pos_vel_km(time)[0]
 r=(18400.+delta-tr.NOMINAL_BTO_BIAS_US)*tr.C_LIGHT_KM_S/2e6-np.linalg.norm(pos-tr.GES_PERTH_ECEF_KM)
 u,v,z=tr.geodetic_to_ecef_km(*np.broadcast_arrays(a,0.,h*.0003048))
 rho=np.hypot(*pos[:2])
 c=(u*u+rho*rho+(pos[2]-z)**2-r*r)/(2*u*rho)
 return np.degrees(np.arctan2(pos[1],pos[0])+np.arccos(c))
def shortest(a,b):
 # Ellipsoidal distance to the original polyline, including bends.
 i=np.searchsorted(y,a);best=1e10
 for j in range(max(0,i-4),min(len(y)-1,i+4)):
  d=lambda t:g.inv(b,a,ref(t),t)[2]
  best=min(best,d(y[j]),d(y[j+1]),minimize_scalar(d,bounds=(y[j],y[j+1]),method='bounded',options={'xatol':1e-10}).fun)
 return np.sign(b-ref(a))*best/1852
def shifts(levels):
 out=[]
 for h in levels:
  b=curve(lat,h)
  for a,lon,k in zip(lat,b,sgn(lat,b)):
   z=ref(a)
   out.append(dict(ft=h,lat=a,kml=z,longitude=lon,residual_at_kml=bto(a,z,h),east_km=g.inv(z,a,lon,a)[2]*np.sign(lon-z)/1000,grid_nm=k,ellipsoid_nm=shortest(a,lon),clock_shift_m=(curve(a,h,stamp+.416)-lon)*D*R*1000*np.cos(a*D)))
 return out
def go():
 a=np.linspace(-40,-25,15001)
 for name,A,B in [('vertices',y,x),('fine',a,ref(a))]:
  r=bto(A,B,20000)
  print(name,'us',np.percentile(r,[0,50,100]))
 for h in [0,20000,40000]:
  b=curve(a,h)
  assert max(abs(bto(a,b,h)))<1e-7
  print(h,'nm',np.percentile(sgn(a,b),[0,50,100]))
 data=shifts([0,10000,20000,29000,30000,32000,35000,37000,39000,40000])
 wr('arc_shifts',data)
 for h in sorted(set(q['ft']for q in data)):
  print(h,*[np.round(np.percentile([q[k] for q in data if q['ft']==h],[0,100]),4) for k in ['grid_nm','ellipsoid_nm','east_km','clock_shift_m']])
 out=[]
 for j,q in enumerate(sweep):
  a,b,h=q['lat_arc7'],q['lon_arc7'],100*q['fl_cmd']
  inside=bool(-40<=a<=-25)
  measured=sgn(a,b) if inside else np.nan;nom=sgn(a,curve(a,h)) if inside else np.nan
  out.append(dict(j=j,inside=int(inside),fl=h/100,mach=q['mach_cmd'],lat=a,lon=b,error_us=bto(a,b,h),actual=measured,nominal=nom,delta=measured-nom,passed=int(q['bto_rms_us']<=60 and q['bfo_rms_hz']<=12 and abs(q['fuel_margin_kg'])<=1000)))
 wr('endpoints',out)
 for z in [[q for q in out if q['inside']],[q for q in out if q['passed'] and q['inside']]]:
  print('commands',len(z),*[np.round(np.percentile([q[k]for q in z],[0,50,100]),3)for k in ['error_us','actual','nominal','delta']])
if __name__=='__main__':go()
