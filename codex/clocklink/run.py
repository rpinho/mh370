import csv, numpy as np
from scipy.optimize import root
from pyproj import Geod,Transformer
g=Geod(ellps='WGS84');rad=np.pi/180
a=6378137.;e2=1-(1-1/298.257223563)**2;K=1852/3600
civil=(99.183389,5.582566);proxy=(96.3423,6.577);target=(95.7581,7.1558)
rows=[r for r in csv.DictReader(open('radio.csv')) if r['mode']=='ray']
obs=[r for r in csv.DictReader(open('measurements.csv')) if r['width_us']]
col=lambda k:np.array([float(r[k]) for r in obs])
T=col('seconds');W=col('width_us');Y=col('raw_us')+col('adjust_us')
earth=Transformer.from_crs(4979,4978,always_xy=True)
def radio(x,y,z):
 u=(T[:,None]-168)/4500
 v=(1-u)**2*((1+2*u)*[18136700.,38071800.,1148500.]+4500*u*[1.88,-1.17,26.90])+u**2*((3-2*u)*[18145100.,38067000.,1206300.]-4500*(1-u)*[1.89,-.92,-1.48])
 d=np.linalg.norm(v-[-2368800.,4881100.,-3342000.],axis=1)+np.linalg.norm(v-np.array(earth.transform(x,y,z)).T,axis=1)
 return d*2e6/299792458-495679-Y
def vel(t,az,mid,D,v0,v1,dv):
 f=np.minimum(np.clip(t/D,0,1),np.clip((354-t)/D,0,1))
 base=np.where(t<177,az,296.)
 course=(base+(mid-base)*f*f*(3-2*f))*rad
 u=np.minimum(t/354,1)
 v=(v0+(v1-v0)*u+4*dv*u*(1-u))*K
 return np.sin(course)*v,np.cos(course)*v
def path(p,az,mid,D,v0,v1,dv,h0,h1,step=3.):
 t=np.unique(np.r_[np.arange(0,T[-1],step),T,354.,np.linspace(0,D,100),np.linspace(354-D,354,100)]);dt=np.diff(t);m=t[1:]-.5*dt
 u,v=vel(m,az,mid,D,v0,v1,dv)
 h=h0+(h1-h0)*np.minimum(m/354,1)
 lat=rad*p[1]
 for _ in range(3):
  z=a/np.sqrt(1-e2*np.sin(lat)**2)
  dy=v*dt/(z**3*(1-e2)/a**2+h)
  lat=p[1]*rad+np.cumsum(dy)-.5*dy
 dx=u*dt/(np.cos(lat)*(z+h))
 c=np.array([p[0]+np.cumsum(dx)/rad,p[1]+np.cumsum(dy)/rad])
 return c[:,np.searchsorted(t,354.)-1],c[:,np.searchsorted(t,T)-1]
def radar():
 yield 'proxy',285,proxy,285,516
 for az in range(275,306):
  for k,dt,d in [('B',1253,173.5),('D',1223,173.5),('V',1253,516*1253/3600)]:
   x,y,b=g.fwd(*civil,az,(d+(1281-dt)*516/3600)*1852)
   yield k,az,(x,y),(b+180)%360,d*3600/dt
def solve(p,az,v0,v1,dv,h0,h1,target=target):
 course=(g.inv(*p,*target)[0]+360)%360
 if course<180:course+=360
 def F(z):
  if not 0<z[1]<354:return [999,999]
  point,_=path(p,az,*z,v0,v1,dv,h0,h1)
  return (point-target)*1e5
 for t in [65,145,15]:
  fit=root(F,[course+(course-(az+296)/2)*t/(354-t),t])
  b,d=fit.x
  if np.linalg.norm(fit.fun)>.01 or not 0<d<=177 or abs(b-az)>120:continue
  for step in [.5,.125]:
   def G(z):return (path(p,az,*z,v0,v1,dv,h0,h1,step)[0]-target)*1e5
   fit=root(G,[b,d]);b,d=fit.x
   if not 0<d<=177 or np.linalg.norm(fit.fun)>.01:break
  else:
   point,xy=path(p,az,b,d,v0,v1,dv,h0,h1,.05)
   miss=g.inv(*point,*target)[2]
   if miss>=.05:raise RuntimeError((miss,d,b,p))
   res=radio(*xy,h0+(h1-h0)*np.minimum(T/354,1))
   return {'mid':b,'turn':d,'rate':1.5*max(abs(b-az),abs(b-296))/d,'miss_m':miss,'ratio':max(abs(res/W)),'r25':max(abs(res[:2]/W[:2])),'r27':max(abs(res[2:5]/W[2:5])),'r28':max(abs(res[5:]/W[5:])),**{'err'+str(i):r for i,r in enumerate(res)}}
 return {}
def run():
 ans=[]
 for k,start,p,az,v0 in radar():
  dist=g.inv(*p,*proxy)[2]/1852
  for row in rows:
   h1=float(row['start_m']);v1=float(row['vin'])
   for dv in (0,20,40):
    for climb,h0 in enumerate((h1,8992.)):
     span=g.inv(*p,*target)[2]/1852
     length=((v0+v1)/2+2*dv/3)*354/3600
     entry=dict(k=k,bearing=start,lon=p[0],lat=p[1],az=az,v0=v0,v1=v1,shift=dist,dv=dv,climb=climb,w=row['w'],kind=row['kind'],sm=row['sm'],excess=length-span,h0=h0,h1=h1)
     if dist<=10 and length>span:entry.update(solve(p,az,v0,v1,dv,h0,h1))
     ans.append(entry)
 keys=list(dict.fromkeys(k for r in ans for k in r))
 with open('cases.csv','w')as f:
  w=csv.DictWriter(f,keys,lineterminator='\n');w.writeheader()
  for r in ans:w.writerow({k:'%.7f'%v if isinstance(v,(float,np.float64)) else v for k,v in r.items()})
if __name__=='__main__':run()
