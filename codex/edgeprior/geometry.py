import csv,numpy as np
from scipy.optimize import brentq,minimize_scalar
from scipy.interpolate import CubicHermiteSpline
from pyproj import Geod,Transformer
g=Geod(ellps='WGS84'); xyz=Transformer.from_crs(4979,4978,always_xy=True)
t=569.416
p=np.array([[18177500,38051700,440000],[18178400,38050800,390500]])
v=np.array([[1.60,-1.51,-81.88],[1.50,-1.58,-83.21]])
s=CubicHermiteSpline([0,600],p,v)(t)
perth=np.array([-2368800,4881100,-3342000])
u=t/600
s2=(1-u)**2*((1+2*u)*p[0]+t*v[0])+u**2*((3-2*u)*p[1]+(t-600)*v[1])
assert max(abs(s2-s))<1e-7
bias=495679.;c=299792458.;ft=.3048;nm=1852.
H=40000*ft
def time(x,y,h):
 z=np.array(xyz.transform(x,y,h)).T
 return (np.linalg.norm(z-s,axis=-1)+np.linalg.norm(perth-s))*2e6/c-bias
def lon(y,h,us):
 # Analytic longitude for intersection of constant range sphere with latitude circle.
 phi=np.radians(y);e=.00669437999014132;N=6378137/np.sqrt(1-e*np.sin(phi)**2)
 rho=(N+h)*np.cos(phi);z=(N*(1-e)+h)*np.sin(phi)
 d=(us+bias)*c/2e6-np.linalg.norm(s2-perth)
 r=np.hypot(*s2[:2]);w=(rho**2+r**2+(z-s2[2])**2-d**2)/(2*rho*r)
 return np.degrees(np.arctan2(s2[1],s2[0])+np.arccos(w))
def arc(x,y,h,us=18400.):
 def objective(q):return g.inv(x,y,lon(q,h,us),q)[2]
 r=minimize_scalar(objective,bounds=(y-1.5,y+1.5),method='bounded',options={'xatol':1e-11})
 assert r.success and abs(r.x-y)<1.4 and abs(time(lon(r.x,h,us),r.x,h)-us)<1.e-5
 return np.sign(time(x,y,h)-us)*r.fun/nm
def other(x,y,h,us):
 def length(q):
  a=brentq(lambda z:time(z,q,h)-us,80,98)
  return g.inv(x,y,a,q)[2]
 a,b=y-1.3,y+1.3
 for step in range(45):
  m=a+(b-a)/3;n=b-(b-a)/3
  if length(m)<length(n):b=n
  else:a=m
 return length((a+b)/2)/nm
def save(name,rows):
 with open(name+'.csv','w') as f:
  w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
  w.writeheader()
  for q in rows:w.writerow({k:round(v,8) if type(v)in [float,np.float64]else v for k,v in q.items()})
def read(name):return list(csv.DictReader(open(name+'.csv')))
def tests():
 rng=np.random.default_rng(136)
 n=4096
 y=rng.uniform(-39,-36,n);h=rng.uniform(0,H,n);z=rng.uniform(18337,18463,n)
 x=lon(y,h,z)
 assert np.max(abs(time(x,y,h)-z))<1.e-5
 assert (time(x+.1,y,h)>z+10).all() and (time(x-.1,y,h)<z-10).all()
 assert (abs(time(x[rng.permutation(n)],y,h)-z)<.01).sum()<10
 # Normal offsets to the same arc, independently projected near the point.
 a=lon(y-.00001,h,z);b=lon(y+.00001,h,z)
 azi=g.inv(a,y-.00001,b,y+.00001)[0]
 step=rng.uniform(-80000,80000,n)
 xx,yy,_=g.fwd(x,y,azi+90,step)
 err=np.array([arc(i,j,k,l)*nm for i,j,k,l in zip(xx,yy,h,z)])-step
 print('4096 normal recoveries worst m', round(max(abs(err)),8))
 assert max(abs(err))<.001
def run():
 tests()
 records=read('cells');states=read('checked')
 assert len(records)==324 and len(states)==262 and all(q['hot']=='1'for q in states)
 results=[]
 for a in records:
  i=int(a['i']);d=int(a['duration']);j=states[i]
  assert a['kind']==j['id'].split('-')[1].split('_')[1] and a['passed']=='1'
  x,y,T=[float(a[k])for k in ['lon','lat','time']]
  x0,y0,h0,x1,y1,h1,v0,v1=[float(j[k]) for k in ['x0','y0','h0','x1','y1','h1','sink0','sink1']]
  assert abs(time(x0,y0,h0)-float(j['b0']))<.2
  dr0=g.inv(x0,y0,x,y)[2]/nm;dr1=g.inv(x1,y1,x,y)[2]/nm
  endroll=55+d
  result=dict(i=i,hold=d,x=x,y=y,selected=int(i in [0,132]and 93<=d<=98),from0_nm=dr0,from1_nm=dr1,from0_s=T+8.027,from1_s=T,level_bank_s=T-endroll,from0_ft=h0/ft,from1_ft=h1/ft,rate0_fpm=v0*60/ft,rate1_fpm=v1*60/ft,avg_fpm=h1/ft*60/T,straight_ratio=dr1*nm/h1,nominal=arc(x,y,H),actual_h=arc(x,y,h0),actual_fit=arc(x,y,h0,float(j['b0'])),lower=arc(x,y,H,18337),higher=arc(x,y,H,18463),sea=arc(x,y,0),sea_lower=arc(x,y,0,18337),sea_higher=arc(x,y,0,18463))
  results.append(result)
 save('offsets',results)
 sel=[q for q in results if q['selected']]
 assert len(sel)==12
 full=[q for q in results if q['i']in [0,132]and q['hold']in[90,100]]
 assert len(full)==4
 print('independent nominal maximum difference m',round(max(abs(abs(q['nominal'])-other(q['x'],q['y'],H,18400))*nm for q in sel+full),6))
 for name,data in [('focus',sel),('original',full),('all',results)]:
  print(name,len(data))
  for key in list(data[0])[5:]:
   a=np.array([q[key]for q in data])
   print(key,round(a.min(),4),round(a.max(),4),*[np.sum(abs(a)<=n)for n in (15,25)]if key in list(data[0])[-8:]else [])
if __name__=='__main__':run()
