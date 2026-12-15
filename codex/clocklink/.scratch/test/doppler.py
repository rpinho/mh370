from run import *
def diagnostic(p,az,b,d,v0,v1,dv,h):
 _,xy=path(p,az,b,d,v0,v1,dv,h,h,.125)
 U,V=vel(T,az,b,d,v0,v1,dv)
 def gap(dt):
  X,Y,_=g.fwd(*xy,np.arctan2(U,V)/rad,np.hypot(U,V)*dt/(1+h/a))
  pos=np.array(earth.transform(X,Y,np.full(len(T),h))).T
  ground=np.array(earth.transform(X,Y,np.zeros_like(T))).T
  u=(T[:,None]+dt-168)/4500
  S=(1-u)**2*((1+2*u)*[18136700.,38071800.,1148500.]+4500*u*[1.88,-1.17,26.90])+u**2*((3-2*u)*[18145100.,38067000.,1206300.]-4500*(1-u)*[1.89,-.92,-1.48])
  norm=lambda z:np.linalg.norm(z,axis=1)
  ideal=42164000*np.array([np.cos(64.5*rad),np.sin(64.5*rad),0])
  return 1646652500*(norm(S-pos)-norm(ideal-ground))+3615152500*norm(S-[-2368800.,4881100.,-3342000.])
 return 161-3*(T-195)/(1066-195)-(gap(.1)-gap(-.1))/(.2*299792458)-col('freq_Hz')
rs=[r for r in csv.DictReader(open('cases.csv')) if r['climb']=='0' and r['rate'] and float(r['rate'])<=1.5]
res=np.array([diagnostic((float(r['lon']),float(r['lat'])),*[float(r[k]) for k in ['az','mid','turn','v0','v1','dv','h0']])for r in rs])
print('level-only approximate diagnostic peaks',len(rs),np.round(res.min(0),2),np.round(res.max(0),2))
print('within 7 Hz of all five 18:27 and 18:28 R measurements',sum(abs(res[:,2:]).max(1)<=7))
