from checks import *
import sys
def coords():
 a={r['site']:(float(r['lon']),float(r['lat']))for r in csv.DictReader(open('sites.csv'))if r['site'] in ['A','B','C','FE0194','FE0196']}
 a.update({r['id']:(float(r['lon']),float(r['lat']))for r in csv.DictReader(open('samples.csv'))if r['old_keep']=='1'})
 assert len(a)==22
 return a
def read(f,h):
 raw=Path(f).read_bytes();assert hashlib.sha256(raw).hexdigest()==h
 return get(raw)
def build(old,new):
 t,z=read(old,'f94c3c8172827f174a6d1e7065611f1d7f6b942e6d6f6e367b6ff49962ed4e40')
 u,y=read(new,'36652fef0e8c4834ad14dcd6c896d52d48a554debdd8e62d5f6fb08fd9d5a418')
 assert len(t)==1045 and len(u)==1046 and np.array_equal(t,u[:-1])and np.array_equal(z,y[:-1],equal_nan=True)
 q=y[u>=dt.datetime(2026,12,6,tzinfo=dt.timezone.utc).timestamp()]
 assert len(q)==369
 np.savez_compressed('fixes.npz',past=q[:-2,:2],latest=q[-2:])
def run():
 data=np.load('fixes.npz')
 rows=data['latest'];a,b=rows
 v,c=step(rows[:1,:2],rows[1:,:2],'nm')
 assert abs(v[0]-b[2])<=.05 and np.isnan(b[3])
 dist=geo.inv(*a[:2],*b[:2])[2]
 print('speed',v[0],'shown',b[2],'distance m',dist)
 p=np.vstack([data['past'],a[:2]])
 assert np.max(np.abs(step(p[:-1],p[1:],'ellipsoid')[0]))<25
 with open('compare.csv','w')as file:
  w=csv.writer(file);w.writerow(['id','prior_min_km','last_km','new_min_km','entire_new_segment_lower_km'])
  for k,(x,y) in coords().items():
   earlier=geo.inv(*p.T,np.full(len(p),x),np.full(len(p),y))[2].min()
   d=geo.inv(*b[:2],x,y)[2]
   assert d-dist>earlier and d-25000>earlier
   w.writerow([k,*np.round([earlier/1000,d/1000,min(earlier,d)/1000,(d-dist)/1000],4)])
if __name__=='__main__':
 lab()
 if len(sys.argv)>1:build(*sys.argv[1:])
 run()
