from line import *
from extract import sites
import csv,json
from scipy.ndimage import map_coordinates
from pyproj import Transformer,Geod
tr=Transformer.from_crs(4326,3857,always_xy=True)
g=Geod(ellps='WGS84')
src=np.load('local.npz')
def assess(k,r,angles):
 z=src[k];x0,y0,ds=src[k+'info']
 p=sites()[k]
 def grid(lon,lat):
  a,b=tr.transform(lon,lat)
  return (a-x0)/ds,(y0-b)/ds
 x,y=grid(*p)
 def path(d):return grid(*g.fwd(*np.broadcast_arrays(*p,angles[:,None],d))[:2])
 u,v=path(float(r));u=u[:,0];v=v[:,0]
 h=horizon(z,x,y,u,v)
 # Use independent WGS84 points at 2 m plus sub-metre samples
 # at the target and predicted grid boundaries, where curvature is concentrated.
 den=np.arange(0,r,2)
 def crossings(o,e):
  axis=np.arange(-10,12)+np.floor(o)
  return np.clip((axis[None,:]-o)*r/np.where(e==o,np.inf,e-o)[:,None],.0001,r)
 a=np.column_stack([crossings(x,u),crossings(y,v)])
 d=np.column_stack([np.tile(den,(len(h),1)),a,np.maximum(a-.02,.0001),np.minimum(a+.02,r),np.full(len(h),.0001),np.full(len(h),r)])
 X,Y=path(d)
 vals=map_coordinates(z,[Y,X],order=1)
 b=np.max((vals[:,1:]-vals[:,0,None])*r/d[:,1:],axis=1)+vals[:,0]-vals[:,-1]
 return h,b
with open('refined.csv','w')as f:
 w=csv.writer(f);w.writerow('site range_m n max_error_m flips100 at100'.split())
 for k in sites():
  for r in (500,800,1000):
   h,b=assess(k,r,np.arange(360,dtype=float))
   assert np.isfinite(h+b).all()
   w.writerow([k,r,len(h),round(float(np.max(abs(h-b))),5),int(np.sum((h>100)!=(b>100))),int(np.sum(b>100))])
with open('catalogue.csv','w') as f:
 w=csv.writer(f);w.writerow('contact azimuth range_m listed_height needed_height dense_height'.split())
 for row in json.load(open('contacts.json')):
  k=row['CONTACT_RE'];r=row['RANGE_CONT'];angles=(np.array([-90,90])+row['HEADING_D'])%360
  h,b=assess(k,r,angles)
  for az,x,y in zip(angles,h,b):w.writerow([k,az,r,row['FISH_HEIGH'],round(x,4),round(y,4)])
