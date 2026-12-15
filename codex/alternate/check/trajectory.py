"""Conditional forward tests using sea-surface currents plus parametric downwind leeway."""
import numpy as np,csv,re
from pathlib import Path
from pyproj import Geod
from scipy.interpolate import RegularGridInterpolator
from winds import file
G=Geod(ellps='WGS84')
def winds(v):
 s=file(v)
 T,Y,X=[np.fromstring(a,sep=',') for a in re.findall(r'\.(?:time|lat|lon)\[\d+\]\n([^\n]+)',s)]
 t=T-1877472
 assert np.array_equal(t,np.arange(0,385,6))
 a=np.full((len(t),len(Y),len(X)),np.nan)
 for i,j,series in re.findall(r'^\[(\d+)\]\[(\d+)\], (.+)$',s,re.M):
  a[int(i),int(j)]=np.fromstring(series,sep=',')
 assert np.max(abs(a))<40
 return (t,Y,X),a
def make():
 f=np.load('velocity.npz')
 assert np.array_equal(f['t'][[0,-1]],[0,384]) and max(np.diff(f['t']))==6
 c=RegularGridInterpolator((f['t'],f['y'],f['x']),f['uv'].transpose(1,2,3,0)/1000.,bounds_error=False,fill_value=np.nan)
 a,u=winds('uwnd');b,v=winds('vwnd')
 assert all(np.array_equal(x,y) for x,y in zip(a,b))
 w=RegularGridInterpolator(a,np.stack((u,v),axis=-1),bounds_error=False,fill_value=np.nan)
 return c,w
c,w=make()
def flow(t,xy,wind):
 y=xy[:,1]
 args=np.column_stack((np.full(len(y),t),y,xy[:,0]))
 vel=c(args)+w(args)*wind[:,None]
 a=6378137.;e2=0.00669437999014
 lat=np.radians(y);q=1-e2*np.sin(lat)**2
 return np.degrees(3600*vel/np.column_stack((a*np.cos(lat)/np.sqrt(q),a*(1-e2)/q**1.5)))
start=1/3;end=364.
def step(t,p,dt,wind):
 k=flow(t,p,wind)
 l=flow(t+dt/2,p+k*(dt/2),wind)
 m=flow(t+dt/2,p+l*(dt/2),wind)
 n=flow(t+dt,p+m*dt,wind)
 return p+(k+2*l+2*m+n)*(dt/6)
def run(p,wind,t0=start,t1=end,dt=1.,noise=0.,seed=3108,track=False):
 p=np.asarray(p,float).copy()
 rng=np.random.default_rng(seed)
 hist=[p.copy()]
 ts=np.linspace(t0,t1,int(np.ceil(abs(t1-t0)/dt))+1)
 for t,h in zip(ts,np.diff(ts)):
  p=step(t,p,h,wind)
  if noise:
   # noise = RMS radial displacement per sqrt(day) in nautical miles
   n=rng.normal(size=p.shape)*noise*1852*np.sqrt(abs(h)/48)
   p=np.column_stack(G.fwd(*p.T,np.degrees(np.arctan2(n[:,0],n[:,1])),np.linalg.norm(n,axis=1))[:2])
  if track:hist.append(p.copy())
 if track:return ts,np.array(hist)
 return p
sites={'A':(92.69278,-34.81045),'B':(92.70389,-34.81773),'C':(92.62271,-34.78569),'W':(91.24056,-35.69682),'SE':(92.435,-35.87045),'CSIRO':(92.8,-35.6),'FE0086':(92.31011,-35.11777)}
obs=list(csv.DictReader(open('objects.csv')))
coords=np.array([[float(r['lon']),float(r['lat'])] for r in obs])
sc=np.array([int(r['scene']) for r in obs])
level=np.array([int(r['origin']) for r in obs])
def dist(p,q):
 x,y,u,v=np.broadcast_arrays(p[...,0],p[...,1],q[...,0],q[...,1])
 return G.inv(x,y,u,v)[2]/1000
def measure(p):
 d=dist(p[:,None,:],coords[None,:,:])
 return np.column_stack([np.min(d[:,m],axis=1) for m in [level>=1,level>=5,*[sc==i for i in range(1,5)]]])
def initial():
 return np.repeat(list(sites.values()),3,axis=0),np.tile([0.,.012,.03],len(sites))
if __name__=='__main__':
 p,f=initial()
 ts,tr=run(p,f,track=True)
 q=tr[-1];assert np.isfinite(q).all()
 np.savez_compressed('tracks.npz',ts=ts,tr=tr)
 a=dist(q,run(p,f,dt=.5));b=dist(p,run(q,f,t0=end,t1=start))
 with open('endpoints.csv','w') as fp:
  writer=csv.writer(fp);writer.writerow('site windage lon0 lat0 lon lat nearest_km level5_km scene1_km scene2_km scene3_km scene4_km step_error_km inverse_error_km'.split())
  for name,values in zip(np.repeat(list(sites),3),np.column_stack((f,p,q,measure(q),a,b))):
   writer.writerow([name,*values.round(6)])
 print('max convergence km',max(a),'inverse km',max(b))
