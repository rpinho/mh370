import json,numpy as np,hashlib,datetime,csv,subprocess,sys
from pyproj import Geod
from pathlib import Path
url='https://raw.githubusercontent.com/trise5631/trise5631.github.io/dd83657be8291324703785109dad339bb9efd45c/tracking.js'
g=Geod(ellps='WGS84')
def low(d,t,s=50):
 return np.maximum.reduce([np.zeros_like(t),d[:-1]-s*t,d[1:]-s*t,(d[:-1]+d[1:]-s*t)/2])
def check():
 rng=np.random.default_rng(88)
 for _ in range(4096):
  p,q,m=rng.uniform(-3,3,(3,2));c=rng.uniform(-1,1,2)
  a,b=np.linalg.norm(np.array([p,q])-c,axis=1)
  d=np.linalg.norm(m-c)
  length=np.linalg.norm(p-m)+np.linalg.norm(m-q)
  assert low(np.array([a,b]),np.array([length]),1)[0]<=d+1.e-9
  assert low(np.array([a+20,b+20]),np.array([length]),1)[0]>d
 print('4096 detours and shifted nulls')
def create():
 p=Path('../raw/tracking.js')
 if not p.exists():subprocess.run(['curl','-fsSL',url,'-o',p],check=True)
 raw=p.read_bytes()
 assert hashlib.sha256(raw).hexdigest()=='a57de146a9b7b934ba52012f3c345cff6799a7d9374ac2a77312a095f5528707'
 z=json.loads(raw[6:-1])['data']['ARMADA 86 05']
 dates=[datetime.datetime.fromisoformat(r[0])for r in z]
 t=np.diff([u.timestamp()/3600 for u in dates])
 ll=np.array([[a[2],a[1]]for a in z])
 d0=g.inv(*ll[:-1].T,*ll[1:].T)[2]/1000
 assert (d0<50*t).all() and (t>0).all()
 data={'flags':np.array([r[-1]for r in z]),'t':t,'motion':d0,'time':np.array([r[0] for r in z])}
 for r in csv.DictReader(open('modeled.csv')):
  x,y=[float(r[k])for k in ('lon','lat')]
  a,b,d=g.inv(np.full(len(ll),x),np.full(len(ll),y),*ll.T)
  data[r['row']]=d/1000
 np.savez_compressed('distances.npz',**data)
if __name__=='__main__':
 check()
 if '--refresh'in sys.argv:create()
 src=np.load('distances.npz');t=src['t'];d0=src['motion']
 print('from to',src['time'][0],src['time'][-1],'n',len(t)+1,'gaps h',t.max(),'max observed speed',round(float(max(d0/t)),3))
 assert (t>0).all() and np.max(d0/t)<50
 out=[]
 for row in csv.DictReader(open('modeled.csv')):
  if row['blank_1km']!='1':continue
  d=src[row['row']]
  assert (np.abs(np.diff(d))<=d0+1e-8).all()
  bound=low(d,t)
  assert np.allclose(bound,(d[:-1]+d[1:]-50*t)/2)
  i=bound.argmin()
  out.append([row['row'],src['time'][i],round(d.min(),3),round(bound.min(),3),round((bound.min()-1)*2/65/1.852,4)])
 with open('december.csv','w')as f:
  w=csv.writer(f);w.writerow(['row','start_utc','closest_fix_km','lower_bound_km','min_speed_kt']);w.writerows(out)
 print('lowest',min(out,key=lambda r:r[-1]))
 print('excluded 3.6kt,4kt',sum(r[-1]>3.6 for r in out),sum(r[-1]>4 for r in out))
 for r in out:
  if r[0]in ['207','386','417']:print(r)
def pairs(t,max_h):
 u=np.r_[0,np.cumsum(t)];l,r=np.triu_indices(len(t))
 ok=u[r]-u[l+1]<=max_h
 l,r=l[ok],r[ok]
 return l,r,np.minimum(max_h,u[r+1]-u[l])
def rate(d,t,indices,err=0):
 v=np.maximum(0,low(d,t)-1-err)
 i,j,h=indices
 return ((v[i]+v[j])/h).min()/1.852
def brute(d,t,h):
 limits=low(d,t)
 u=np.r_[0,np.cumsum(t)]
 return min((max(0,limits[i]-1)+max(0,limits[j]-1))/min(h,u[j+1]-u[i])/1.852 for i in range(len(t)) for j in range(i,len(t)) if u[j]-u[i+1]<=h)
rng=np.random.default_rng(89304)
for _ in range(4096):
 d=rng.uniform(100,125,6);t=rng.uniform(.5,1,5);h=rng.uniform(.5,3)
 assert np.isclose(brute(d,t,h),rate(d,t,pairs(t,h)))
print('4096 direct pairwise controls')
for stride,h,err in [(1,65,0),(0,65,0),(-1,65,0),(1,65,5),(2,65,0),(4,65,0),(8,65,0),(1,72,0),(1,96,0)]:
 t=src['t']
 selector=np.arange(0,len(t),stride)if stride>0 else np.flatnonzero(src['flags']==-stride)
 indices=np.unique(np.r_[0,selector,len(t)])
 dt=np.diff(np.r_[0,np.cumsum(t)][indices])
 choices=pairs(dt,h)
 results=[(rate(src[r[0]][indices],dt,choices,err),r[0])for r in out]
 print('stride, longest gap, endurance, position error, minimum necessary kt, excluded at 4 kt',stride,dt.max(),h,err,round(float(min(results)[0]),4),sum(v>4 for v,_ in results),'selected',[(j,round(float(v),4))for v,j in results if j in ['207','386','417']])
