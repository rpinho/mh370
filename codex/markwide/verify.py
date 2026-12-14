"""Independent footprint test via geodesic distance to nearest native pixel center.
For every pixel that could intersect the disk compare nearest point on rectangle
using metric lower bound. Report both coarse and detailed limits."""
import csv, numpy as np, rasterio as rio, json
from pyproj import Geod
from paths import paths
from contextlib import ExitStack
g=Geod(ellps='WGS84')
def limits(ds,x,y,other):
 best=999.;certain=999.
 for i,src in enumerate(ds):
  a,b=src.index(x-.004,y+.004);c,d=src.index(x+.004,y-.004)
  a=max(a,0);b=max(b,0);c=min(c+1,src.height);d=min(d+1,src.width)
  if c<=a or d<=b:continue
  z=src.read(1,window=((a,c),(b,d)))
  yy,xx=np.nonzero((z<256)&((z!=0) | ((i==1) and other)))
  if not len(yy):continue
  X,Y=src.transform*(xx+b+.5,yy+a+.5)
  dist=g.inv(np.full_like(X,x),np.full_like(Y,y),X,Y)[2]
  best=min(best,dist.min())
  dx,dy=src.res
  assert 0<dx<.000056 and 0<dy<.000050
  sx=g.inv(x,y-.005,x+.001,y-.005)[2]*1000-.01
  sy=g.inv(x,y+.005,x,y+.006)[2]*1000-.01
  certain=min(certain,np.hypot(np.maximum(0,abs(X-x)-dx/2)*sx,np.maximum(0,abs(Y-y)-dy/2)*sy).min())
 assert certain>120 and best>120,(certain,best)
 return min(330,certain),min(330,best)
def rows(p):
 return [r for r in csv.DictReader(open(p+'.csv')) if r['has_disk']=='yes']
with ExitStack()as st,open('verification.csv','w')as f:
 ds=[st.enter_context(rio.open(p)) for p in paths]
 w=csv.writer(f,lineterminator='\n')
 w.writerow('name id outer nearest_pixel_lb center_lb original_gp old_m'.split())
 old=rows('../../markfullscan/src/primary_refined')
 for nm in ['primary','dhj0valid']:
  for enc in ['enclosed','unresolved']:
   k=nm+'_'+enc
   out=rows(k+'_refined')
   matches=set()
   for r in out:
    x,y=float(r['test_lon']),float(r['test_lat'])
    a,b=limits(ds,x,y,nm=='dhj0valid')
    m,n=min((g.inv(x,y,float(t['test_lon']),float(t['test_lat']))[2],t['component']) for t in old)
    w.writerow([k,r['component'],r['outer'],'%.3f'%(np.floor(a*1000)/1000),'%.3f'%(np.floor(b*1000)/1000),n,'%.2f'%m])
    if m<120:matches.add(n)
   print(k,len(out),'confirmed witnesses',len(set(r['outer']for r in out)),'outer regions',len(matches),'of 15 matched',flush=True)
