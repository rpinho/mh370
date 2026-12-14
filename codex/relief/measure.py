from line import *
from extract import sites
import csv
from scipy.ndimage import map_coordinates,binary_dilation
from pyproj import Transformer,Geod
tr=Transformer.from_crs(4326,3857,always_xy=True)
g=Geod(ellps='WGS84')
src=np.load('local.npz')
def fwd(lon,lat,az,d):
 return g.fwd(*np.broadcast_arrays(lon,lat,az,d))[:2]
def run(key,p,sft,az,r):
 z=src[key];x0,y0,ds=src[key+'info']
 def grid(lon,lat):
  a,b=tr.transform(lon,lat)
  return (a-x0)/ds,(y0-b)/ds
 if sft:p=g.fwd(*p,az,sft)[:2]
 angles=np.arange(360,dtype='f8')
 x,y=grid(*p);u,v=grid(*fwd(*p,angles,r))
 assert v[0]<y and u[90]>x and abs(v[90]-y)<.01
 h=horizon(z,x,y,u,v)
 valid=np.isfinite(h)
 def report(h):
  t=h[valid]
  return [len(t),round(float(np.max(t)),3)if len(t)else '',*[int(np.count_nonzero(t>a))for a in [50,100,150]]]
 if sft:return report(h)
 axis=np.arange(0,r+1,2)/r
 X,Y=grid(*fwd(*p,angles[:,None],axis[None,:]*r))
 def direct(order):
  if order==3:
   zz=np.nan_to_num(z,nan=float(np.nanmedian(z)))
   bad=map_coordinates(binary_dilation(~np.isfinite(z),iterations=5).astype(float),[Y,X],order=0).max(1)>0
  else:zz=z
  vals=map_coordinates(zz,[Y,X],order=order)
  result=np.max((vals[:,1:]-vals[:,0,None])/axis[None,1:],axis=1)+vals[:,0]-vals[:,-1]
  if order==3:result[bad]=np.nan
  return result
 b=direct(1);c=direct(3)
 both=valid&np.isfinite(b);gap=abs(b[both]-h[both])
 return report(h)+[int(both.sum()),round(float(gap.max()),3)if len(gap)else '',int(np.count_nonzero((b[both]>100)!=(h[both]>100))),int(np.isfinite(c).sum()),int(np.count_nonzero(c>100))]
header='site shift_m azimuth distance n peak blocked50 blocked100 blocked150'.split()
with open('central.csv','w')as f,open('shift.csv','w')as q:
 w=csv.writer(f);s=csv.writer(q)
 w.writerow(header+' dense_n dense_max_diff_m dense_flips cubic_n cubic100'.split());s.writerow(header)
 for key,p in sites().items():
  for r in (500,800,1000):
   w.writerow([key,0,0,r]+run(key,p,0,0,r))
   for offset in [500,1000]:
    for az in range(0,360,15):s.writerow([key,offset,az,r]+run(key,p,offset,az,r))
