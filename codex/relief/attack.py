# Post-selection robustness of the 100 m, 1.7 km result
from line import *
from extract import sites
import csv
from pyproj import Geod,Transformer
from scipy.ndimage import map_coordinates
g=Geod(ellps='WGS84');tr=Transformer.from_crs(4326,3857,always_xy=True)
src=np.load('local.npz');k='13102';z=src[k];x0,y0,s=src[k+'info']
def grid(pt):
 X,Y=tr.transform(*pt);return (X-x0)/s,(y0-Y)/s
def points(p,az,d):return grid(g.fwd(*np.broadcast_arrays(*p,az,d))[:2])
def calc(p,method):
 rays,dist=np.meshgrid(np.arange(180),np.arange(700,1001,25))
 az=np.stack([rays,rays+180]);r=np.stack([dist,1700-dist])
 x,y=grid(p);u,v=points(p,az,r)
 if method=='spline':
  t=np.r_[0.,.0001,np.arange(1,201)/200.]
  X,Y=points(p,az[...,None],r[...,None]*t)
  assert np.isfinite(z[20:61,20:61]).all()
  b=map_coordinates(z[20:61,20:61],[Y-20,X-20],order=3)
  e=b[...,-1]-b[...,0]
  h=np.max((b[...,1:]-b[...,0,None])/t[1:],axis=-1)-e
 else:
  h=horizon(z,x,y,u.ravel(),v.ravel()).reshape(az.shape)
  e=bed(z,u,v)-bed(z,np.array(x),np.array(y))
 valid=np.isfinite(h).all(0)&(np.hypot(r,e+100)<=1000).all(0)
 blocked=valid&(h>100).all(0)
 if method!='shift':
  with open(method+'.csv','w')as f:
   w=csv.writer(f);w.writerow(['az_deg','pairs','both'])
   for angle in range(180):w.writerow([angle,int(valid[:,angle].sum()),int(blocked[:,angle].sum())])
 return [int(valid.sum()),int(blocked.sum())]
with open('attack.csv','w')as f:
 w=csv.writer(f);w.writerow(['method','offset_m','azimuth','total','both'])
 for m in ['bilinear','spline']:
  result=calc(sites()[k],m)
  if m=='bilinear':assert result==[1926,608]
  w.writerow([m,0,0,*result])
 for d in [50,100,250,500,1000]:
  for az in range(0,360,15):
   p=g.fwd(*sites()[k],az,d)[:2]
   w.writerow(['shift',d,az,*calc(p,'shift')])
