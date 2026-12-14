from pathlib import Path
import numpy as np,csv,json,datetime as dt
from pyproj import Geod
G=Geod(ellps='WGS84')
def inv(a,b):return G.inv(*a.T,*b.T)
def midpoint(A,B):
 z,_,d=inv(A,B)
 return np.column_stack(G.fwd(*A.T,z,d/2)[:2])
def ball(A,B):
 def e(x):
  a,b=np.radians(x).T
  return np.column_stack([np.sin(a)*np.cos(b),np.cos(a)*np.cos(b),np.sin(b)])
 x,y,z=(e(A)+e(B)).T
 return np.degrees(np.column_stack([np.arctan2(x,y),np.arctan2(z,np.hypot(x,y))]))
def load(key):
 k=key
 if k.startswith('D')or k=='N':k='current'
 if k=='J':k='phase3'
 data=json.JSONDecoder().raw_decode(Path(k+'.js').read_text(),6)[0]
 rows=next(iter(data['data'].values()))
 if key=='N':rows=[r for r in rows if r[0]<'2026-12-01']
 elif k=='current':rows=[r for r in rows if '2026-12-01'<=r[0]<='2026-12-13 21:00Z']
 if k=='phase3':rows=[r for r in rows if '2025-12-31'<=r[0]<'2026-01-24']
 if key in ['D0','D1']:rows=rows[int(key[1])::2]
 t=np.array([dt.datetime.strptime(r[0],'%Y-%m-%d %H:%MZ')for r in rows])
 xy=np.array([[r[2],r[1]]for r in rows])
 h=.5 if key in ['D','N']else 1
 tau=np.array([(q-t[0]).total_seconds()/3600 for q in t])
 assert np.all(np.diff(tau)>0) and np.isfinite(xy).all()
 return xy,t,tau,h
def offset(A,C,B):
 M=midpoint(A,B)
 az,_,distance=inv(M,C)
 heading,_,_ =inv(M,B)
 return distance,distance*np.cos(np.deg2rad(az-heading)),abs(distance*np.sin(np.deg2rad(az-heading)))
def tests():
 rng=np.random.default_rng(1221)
 n=4096
 M=rng.uniform([85,-45],[108,-22],(n,2))
 head=rng.uniform(-180,180,n);d=rng.uniform(100,15000,n)
 def leg(ang,dist):return np.column_stack(G.fwd(*M.T,ang,dist)[:2])
 A=leg(head,-d);B=leg(head,d)
 assert offset(A,M,B)[0].max()<1e-6
 a=rng.uniform(0,6600,n)
 err,along,lat=offset(A,leg(head+90,a),B)
 assert max(abs(err-a))<1e-6 and max(abs(along))<1e-5 and max(abs(lat-a))<1e-6
 ids=rng.permutation(n)
 wrong=sum(offset(A,M[ids],B)[0]<1)
 assert wrong<10
 assert max(inv(ball(A,B),M)[2])<.3
 print('exact planted and lateral',n,'shuffled within 1m',wrong)
def compare(k):
 p,t,tau,h=load(k)
 a,b,c=p[:-2],p[1:-1],p[2:]
 azi,_,leg=inv(p[:-1],p[1:])
 leg=leg/h/1852
 z,_,meters=inv(a,c)
 rate=meters/1852/(2*h)
 errors,along,lat=offset(a,b,c)
 mode=inv(ball(a,c),b)[2]
 flat=inv(.5*(a+c),b)[2]
 def diff(u,v):return abs((u-v+180)%360-180)
 prev=np.diff(tau)==h
 valid=prev[:-1]&prev[1:]
 steady=np.full(len(rate),'unknown',dtype='U10')
 for i in range(2,len(rate)-2):
  ids=[i-2,i,i+2]
  if not valid[ids].all() or min(rate[ids])<.5 or max(rate[ids])>20:continue
  straight=max(diff(z[ids],z[i]))<=15 and max(abs(rate[ids]/rate[i]-1))<=.25
  steady[i]='straight'if straight else 'nonsteady'
 def rec(i):
  code='gap'if not valid[i]else'core'if max(leg[i],leg[i+1])<=20 else 'fast'
  area=all(87<=x<=101 and -45<=y<=-25 for x,y in [a[i],c[i]])
  speed='slow'if rate[i]<=3 else 'middle'if rate[i]<=6 else 'fast'
  turn=diff(azi[i],azi[i+1]) if min(leg[i],leg[i+1])>=.5 else None
  group='unknown'if turn is None else'le15'if turn<=15 else 'gt15'
  return [k,i+1,t[i+1],2*h,(i+1)%2,code,int(area),round(rate[i],6),speed,steady[i],group,*[round(v,5) for v in (errors[i],along[i],lat[i],mode[i],flat[i],(leg[i]+leg[i+1]-2*rate[i])*h*1852,leg[i],leg[i+1])]]
 return [rec(i)for i in range(len(rate))]
KEYS=['sc1','sc2','sc3','sc4','phase1','phase2','J','D','D0','D1','N']
if __name__=='__main__':
 tests()
 with open('hidden.csv','w')as f:
  w=csv.writer(f);w.writerow('period row time h parity include area kn speed trend posthoc d_m along_m lateral_m sph_m flat_m added_m first_kn last_kn'.split())
  for k in KEYS:w.writerows(compare(k))
