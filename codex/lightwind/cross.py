"""Time-domain midpoint integration of along-arc distances versus the earlier integral over distance."""
from wind import *
from pyproj import Transformer
def check(rows):
 y=np.array([float(r['lat'])for r in rows]);x=np.array([float(r['lon'])for r in rows])
 point=lambda x:np.full_like(y,x)
 az,_,length=g.inv(point(light[0]),point(light[1]),x,y)
 speed=np.array([float(r['control'])for r in rows])
 mach=np.array([r['kind']=='mach'for r in rows]);wind=rows[0]['weather']
 def state(d):
  lon,lat,back=g.fwd(point(light[0]),point(light[1]),az,d)
  theta=(back+180)*np.pi/180
  a1,b1=6378137.,6356752.314245
  c=np.hypot(a1*np.cos(np.deg2rad(lat)),b1*np.sin(np.deg2rad(lat)))
  east=np.sin(theta)*(1+h*c/a1**2);north=np.cos(theta)*(1+h*c**3/(a1*b1)**2)
  return lon,lat,east,north
 def deriv(t,d):
  X,Y,E,N=state(d)
  temp,U,V,P=met(wind,point(t),X,Y)
  # Solve |v * (E,N) - (U,V)|² = speed².
  b=E*U+N*V;c=U*U+V*V-np.where(mach,speed**2*1.4*287.05287*temp,(speed*1852/3600)**2)
  a=E*E+N*N
  return (b+np.sqrt(b*b-a*c))/a
 d=point(0.);now=t0;deltas=[];tr=Transformer.from_crs(4979,4978,always_xy=True)
 for j,t in enumerate([*ts,t1]):
  n=int(np.ceil((t-now)/25.));dt=(t-now)/n
  for i in range(n):
   v=deriv(now,d)
   d+=dt*deriv(now+.5*dt,d+.5*dt*v)
   now+=dt
  X,Y,_,_=state(d)
  sat=e.SAT(t);pos=np.array(tr.transform(X,Y,point(h))).T
  delays=(np.linalg.norm(pos-sat,axis=1)+np.linalg.norm(e.perth-sat))*2e6/299792458-495679
  ref=np.array([float(r['d'+str(j)])for r in rows]) if j<5 else point(0.)
  deltas.append(abs(delays-[11500,11740,12780,14540,18040,18400][j]-ref))
 print(wind,len(rows),'maximum closure m',max(abs(length-d)),'max timing diff',np.max(deltas))
 assert max(abs(length-d))<6 and np.max(deltas)<.04
if __name__=='__main__':
 rows=e.read('wind.csv')
 assert len(rows)==1092
 for r,q in zip(rows[::2],rows[1::2]):
  assert all(r[k]==q[k]for k in ['kind','lat','weather'])
  assert abs(float(r['max_delay'])-float(q['max_delay']))<.01
  assert (float(r['max_delay'])<=58)==(float(q['max_delay'])<=58)
 for w in ['R1','R2']:
  check([r for r in rows if r['weather']==w and r['kind']!='ground' and r['n']=='960'])
  for m in ['ground','tas','mach']:
   z=[r for r in rows if r['n']=='960' and r['weather']==w and r['kind']==m]
   assert len(z)==91 and not any(float(r['max_delay'])<=29 for r in z)
   print(w,m,[r['lat'] for r in z if float(r['max_delay'])<=58])
