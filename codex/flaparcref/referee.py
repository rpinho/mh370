# Independent SI metres, transformed via PROJ and root search in longitude.
import csv
import numpy as np
from scipy.interpolate import CubicHermiteSpline
from scipy.optimize import brentq
from pyproj import Transformer
to_ecef=Transformer.from_crs('EPSG:4979','EPSG:4978',always_xy=True)
spline=CubicHermiteSpline([600.,1200.],[[18177500.,38051700.,440000.],[18178400.,38050800.,390500.]],[[1.60,-1.51,-81.88],[1.50,-1.58,-83.21]])
g=np.array([-2368800.,4881100.,-3342000.])
def timing(lon,lat,z,t):
 x,y,w=to_ecef.transform(lon,lat,z)
 s=spline(t)
 return (np.linalg.norm(s-g,axis=-1)+np.linalg.norm(s-np.stack([x,y,w],axis=-1),axis=-1))*2e6/299792458-495679.
def root(lat,z,t,b):
 return brentq(lambda lon:timing(lon,lat,z,t)-b,66,130,xtol=1e-12)
def verify():
 rows=list(csv.DictReader(open('arc.csv')))
 assert len(rows)==124 and len(set((r['lat_deg'],r['height_km'])for r in rows))==124
 err=[]
 for row in rows:
  lat=float(row['lat_deg']);h=1000*float(row['height_km'])
  for col,t,b,sd in [('request',1169.416,18400.,63.),('ack',1177.443,18380.,43.)]:
   for tag,offset in [('',0.),('_plus',sd),('_minus',-sd)]:
    x=root(lat,h,t,b+offset)
    err.append(abs(x-float(row[col+tag+'_lon_deg'])))
 assert max(err)<5.1e-10
 print('Independent Brent/PROJ and SI spline',len(err),'solutions max deg difference',max(err))
if __name__=='__main__':verify()
