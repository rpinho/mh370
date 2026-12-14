import csv,numpy as np,hashlib,datetime as dt,json
from pyproj import Geod
from pathlib import Path
geo=Geod(ellps='WGS84')
def angles(x):return (x+180)%360-180
def step(p,q,mode,duration=.5):
 if mode=='ellipsoid':
  hd,_,m=geo.inv(*p.T,*q.T)
 else:
  x,y=np.radians(p).T;u,v=np.radians(q).T
  c=2*np.arcsin(np.sqrt(np.sin((v-y)/2)**2+np.cos(y)*np.cos(v)*np.sin((u-x)/2)**2))
  m=c*(6371008.8 if mode=='sphere' else 1852*60*180/np.pi)
  hd=np.degrees(np.arctan2(np.sin(u-x)*np.cos(v),np.cos(y)*np.sin(v)-np.sin(y)*np.cos(v)*np.cos(u-x)))
 return m/1852/duration,hd%360
def lab():
 n=4096;rng=np.random.default_rng(9441)
 p=rng.uniform([85,-40],[110,1],(n,2));v=rng.uniform(.2,15,n);d=rng.uniform(0,360,n)
 for mode,g in [('ellipsoid',geo),('sphere',Geod(a=6371008.8,f=0)),('nm',Geod(a=1852*60*180/np.pi,f=0))]:
  q=np.c_[g.fwd(*p.T,d,v*926)[0:2]].T
  if q.shape!=p.shape:q=q.T
  speed,course=step(p,q,mode)
  assert abs(speed-v).max()<1e-9 and abs(angles(course-d)).max()<1e-7
  close=lambda a,b:np.count_nonzero((abs(a-v)<.05)&(abs(angles(b-d))<.5))
  idx=rng.permutation(n)
  assert close(speed,course)==n and close(speed[idx],course[idx])<10
  assert close(speed,np.roll(course,7))<30
  assert close(*step(q,p,mode))==0
  print(mode,n,close(speed[idx],course[idx]))
 assert angles(359-1)==-2
def get(raw):
 obj=json.loads(raw[6:-1]);rows=obj['data']['ARMADA 86 05']
 times=[dt.datetime.fromisoformat(r[0])for r in rows]
 assert all((b-a).total_seconds()==1800 for a,b in zip(times,times[1:]))
 t=np.array([x.timestamp() for x in times])
 def val(x):return np.nan if x=='-'else float(x)
 return t,np.array([[r[2],r[1],val(r[4]),val(r[3])]for r in rows])
