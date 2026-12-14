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
def extract(src):
 raw=Path(src).read_bytes()
 assert hashlib.sha256(raw).hexdigest()=='cb03b5bfd6d002aa5630cd7c3ae6049a0ab2b248b6f8a90647df441f7f56c74d'
 t,z=get(raw);assert len(t)==1044
 # Save derived quantities, excluding raw tracks.
 out={}
 for tag in ['sphere','nm','ellipsoid']:
  for window,lo,hi in [('ending',-1,0),('starting',0,1),('center',-1,1)]:
   fromidx=np.arange(1,len(t)-1)
   h,deg=step(z[fromidx+lo,:2],z[fromidx+hi,:2],tag,(hi-lo)*.5)
   out[tag+'_'+window]=np.stack([h,deg],1)
 out['obs']=z[1:-1,2:]
 out['hold']=t[1:-1]>=dt.datetime(2026,12,10,tzinfo=dt.timezone.utc).timestamp()
 np.savez_compressed('motions.npz',**out)
def run():
 data=np.load('motions.npz');v,h=data['obs'].T
 folds=data['hold'];out=[]
 for name in data.files:
  if name in ['obs','hold']:continue
  for kind,subset in [('earlier',~folds),('dec10',folds)]:
   speed,deg=data[name].T
   err=abs(v-speed);de=abs(angles(h-deg));valid=subset&np.isfinite(err)
   paired=valid&np.isfinite(de)&(v>=1)
   fv=np.mean(err[valid]<=.05+1e-10);fh=np.mean(de[paired]<=.5+1e-10)
   match=np.mean((err[paired]<=.05)&(de[paired]<=.5))
   out.append([name,kind,int(valid.sum()),int(paired.sum()),*np.round([fv,fh,match,np.median(err[valid]),np.median(de[paired]),np.max(err[valid])],7)])
 with open('errors.csv','w')as f:
  w=csv.writer(f);w.writerow('model dates speeds paired speed_match course_match both median_speed median_angle peak_speed_error'.split());w.writerows(out)
if __name__=='__main__':
 import sys
 lab()
 if len(sys.argv)>1:extract(sys.argv[1])
 run()
