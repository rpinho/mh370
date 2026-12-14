from pathlib import Path
import csv, numpy as np, datetime as dt
from pyproj import Geod
from scipy.interpolate import interpn
def pair(y,gap):
 assert 0<gap<len(y)
 return np.maximum(y[:-gap],y[gap:])
def tests():
 n=4096;rng=np.random.default_rng(1147)
 a=rng.uniform(3.,7.,(n,369));q=np.arange(n)
 starts=rng.integers(0,239,n);g=130
 a[q,starts]=1.0;a[q,starts+g]=2.
 b=np.maximum(a[:,:-g],a[:,g:])
 assert np.all(b.argmin(1)==starts) and np.all(b.min(1)==2)
 assert all(np.array_equal(pair(x,g),y) for x,y in zip(a,b))
 assert np.sum(b.argmin(1)==np.roll(starts,1))<50
 assert np.all(np.maximum(a[:,:-(g-1)],a[:,g-1:]).min(1)>2)
 print('paired windows',n,'positive and negative controls')
def when(h):return (dt.datetime(2026,12,6)+dt.timedelta(hours=float(h))).isoformat(timespec='seconds')
def run():
 z=np.load('waves.npz')
 p=np.load('positions.npy');t=np.arange(len(p))/2
 geo=Geod(ellps='WGS84')
 rows=list(csv.DictReader(open('track.csv')))
 assert len(t)==len(rows)
 out=[]
 windows=[(116+12.5/60,118),(182.5,183)]
 for j,name in [('n','noaa'),('e','ecmwf')]:
  grids=[z[f+j]for f in 'tyx'];grid=z[name][:,0]
  def query(w,x,y,method='linear'):
   return interpn(grids,grid,np.column_stack([w,y,x]),method=method)
  h=query(t,*p.T);near=query(t,*p.T,method='nearest')
  assert max(abs(h-np.array([float(r[name+'_hs'])for r in rows])))<5.1e-6
  trials=pair(h,130)
  rank=sum(trials<=trials[235]+1.e-10)
  print(name,'largest 1h',max(abs(h[2:]-h[:-2])),'nearest max delta',max(abs(h-near)),'65 hour rank',rank,'/',len(trials),'peak',trials[235])
  for left,right in windows:
   w=np.linspace(left,right,round((right-left)*120)+1)
   x,y=[np.interp(w,t,axis)for axis in p.T]
   vals=[query(w,x,y)]
   for az in np.arange(0,360,45):
    xx,yy,_=geo.fwd(x,y,np.full(len(x),az),np.full(len(x),10000.))
    vals.append(query(w,xx,yy))
   near=query(w,x,y,method='nearest')
   bounds=[min(vals[0]),max(vals[0]),np.min(vals),np.max(vals),min(near),max(near)]
   print(name,when(left),np.round(bounds,5))
   out.append([name,when(left),when(right),*[round(v,6)for v in bounds]])
 with open('windows.csv','w') as f:
  c=csv.writer(f)
  c.writerow('model from_utc through_utc direct_min direct_max detour_min detour_max nearest_min nearest_max'.split())
  c.writerows(out)
if __name__=='__main__':tests();run()
