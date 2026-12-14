from download import *
from scipy.interpolate import RegularGridInterpolator
import numpy as np,csv
from datetime import datetime,timezone
def clock(date):return datetime.fromisoformat(date.replace('Z','+00:00')).timestamp()
def bearing(theta):
 a=np.deg2rad(theta)
 return np.stack([np.cos(a),np.sin(a)],axis=-1)
def delta(a,b):return np.abs((a-b+90)%180-90)
def tests():
 rng=np.random.default_rng(248);n=4096
 u,v=rng.uniform(0,1,(2,n))
 a=rng.uniform(1,6,4)
 f=RegularGridInterpolator([[0,1],[0,1]],a.reshape(2,2))
 val=(1-u)*(1-v)*a[0]+v*(1-u)*a[1]+u*(1-v)*a[2]+u*v*a[3]
 assert np.max(abs(f(np.stack([u,v],1))-val))<1.e-8
 assert sum(abs(f(np.stack([u,v],1))-val[rng.permutation(n)])<1.e-8)<10
 w=rng.uniform(-180,180,n)
 q=rng.uniform(-90,90,n)
 assert np.max(abs(delta(w,w+q)-abs(q)))<1.e-9 and np.max(abs(delta(w,w+180+q)-abs(q)))<1.e-9
 assert abs(np.degrees(np.arctan2(*bearing([359,1]).mean(0)[::-1])))<1.e-7
 print('4096 interpolation, shifted and circular controls')
def build(name,fromd,tod,lat,lon):
 lines=Path(name+'.csv').read_text().splitlines()
 assert lines[0]=='time,latitude,longitude,Thgt,Tdir,Tper'
 z=np.array([[clock(tt),float(y),float(x),float(h),float(d),float(p)]for tt,y,x,h,d,p in csv.reader(lines[2:])])
 times=np.arange(clock(fromd+'T00:00:00Z'),clock(tod+'T23:00:00Z')+1,3600)
 grid=np.full((len(times),2,2,4),np.nan)
 i,j,k=[((d-d0)/step).astype(int)for d,d0,step in [(z[:,0],times[0],3600),(z[:,1],lat,.5),(z[:,2],lon,.5)]]
 assert len(set(zip(i,j,k)))==len(i)
 grid[i,j,k,:]=np.column_stack([z[:,3],bearing(z[:,4]),z[:,5]])
 valid=np.isfinite(grid).all((1,2,3))
 print(name,'valid',sum(valid),'expected',len(valid),'first last',lines[2][:20],lines[-1][:20])
 yy,xx=(-37.25,88.33)if name in ['south','pauseS']else(-34.83235,92.67003)
 w=(yy-lat)*2;b=(xx-lon)*2
 vals=(1-w)*(1-b)*grid[:,0,0]+w*(1-b)*grid[:,1,0]+(1-w)*b*grid[:,0,1]+w*b*grid[:,1,1]
 ref=RegularGridInterpolator([[lat,lat+.5],[lon,lon+.5]],grid.transpose(1,2,0,3))([[yy,xx]])[0]
 assert np.nanmax(abs(ref-vals))<1e-7
 direc=np.degrees(np.arctan2(vals[:,2],vals[:,1]))%360
 for epoch,ix in [('full',valid),('interior',valid&(times>=(times[0]+86400))&(times<=(times[-1]-86400)))]:
  h=vals[ix,0]
  print(epoch,'height',np.quantile(h,[0,.25,.5,.75,1]).round(2),'above 2.5 3 4 5',*[round(np.mean(h>z),3)for z in [2.5,3.,4.,5.]])
 if name.startswith('pause'):
  for label,start,end in [('strict','2016-05-13','2016-05-23'),('trimmed','2016-05-09','2016-06-11'),('attempt','2016-06-12','2016-06-16')]:
   h=vals[valid&(times>=clock(start+'T00Z'))&(times<clock(end+'T00Z')),0]
   print(label,len(h),'height',np.quantile(h,[.1,.5,.9]).round(2),'above 3 and 4',np.mean(h>3).round(3),np.mean(h>4).round(3))
  at=clock('2016-05-24T21Z')
  assert np.array_equal(times[~valid],[at])
  assert np.all(grid[times==at,:,:,0]==0)
  for horizon in (24,48,72,120):
   ok=valid&((times<at)|(times>=at+horizon*3600))&(times>=times[0]+86400)&(times<=times[-1]-86400)
   h=vals[ok,0]
   print('exclude after zero',horizon,'hours',len(h),'median',np.median(h).round(2),'above 3 and 4',np.mean(h>3).round(3),np.mean(h>4).round(3))
 for tag,s,e,hd in [('Apr15','2015-04-15T08','2015-04-15T11',74.01),('Apr16','2015-04-16T14','2015-04-16T17',65.),('Apr17','2015-04-17T14','2015-04-17T16',60.71),('Jul10','2015-07-10T08','2015-07-10T11',47.30),('Julturn','2015-07-10T14','2015-07-10T19',47.30)]:
  ix=np.flatnonzero((times>=clock(s+'Z'))&(times<=clock(e+'Z')))
  if not len(ix):continue
  G=grid[ix]
  D=np.degrees(np.arctan2(G[:,:,:,2],G[:,:,:,1]))%360
  print(tag,'height',vals[ix,0].round(2),'all corners',np.nanmin(G[:,:,:,0]).round(2),np.nanmax(G[:,:,:,0]).round(2),'direction',direc[ix].round(1),'axis offset',delta(direc[ix],hd).round(1),'corner axis bounds',np.nanmin(delta(D,hd)).round(1),np.nanmax(delta(D,hd)).round(1))
  rng=np.random.default_rng(705);a=np.arange(len(ix));j=rng.integers(0,len(valid)-len(a)+1,4096)
  index=j[:,None]+a;index=index[valid[index].all(1)]
  diff=delta(direc[index],hd).mean(1);hs=vals[index,0].mean(1)
  print(tag,'windows',len(index),'as aligned',sum(diff<=delta(direc[ix],hd).mean()),'at least as high',sum(hs>=vals[ix,0].mean()))
if __name__=='__main__':
 tests()
 for arg in args:build(*arg)
