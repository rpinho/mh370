from pathlib import Path
import xml.etree.ElementTree as ET
import sys,hashlib
import numpy as np,rasterio as rio
from rasterio.windows import from_bounds,Window
kml,raw,*imgs=map(Path,sys.argv[1:])
arc=next(pm for pm in ET.parse(kml).iterfind('.//{*}Placemark')if pm.findtext('{*}name')=='Arc 7 at 20000ft')
text=arc.findtext('.//{*}LineString/{*}coordinates')
points=sorted((float(b),float(a)) for a,b,*_ in [s.split(',')for s in text.split()]if -42<=float(b)<=-20 and float(a)>70)
lat,lon=np.array(points).T
assert (np.diff(lat)>0).all()
y=np.linspace(lat.min(),lat.max(),16000)
x=np.interp(y,lat,lon)
q=(y>-34.55)&(y<-33.7)
with rio.open(raw/'mosaic5m_z10_S34_35.tif')as d:edge=d.bounds.right
z=dict(lat=y[q],lon=x[q],edge=edge)
for i,path in enumerate(imgs):
 with rio.open(path)as d:
  w=from_bounds(93.88,-34.26,94.72,-33.99,d.transform).round_offsets().round_lengths()
  w=w.intersection(Window(0,0,d.width,d.height))
  a=d.read(1,window=w)
  mask=(a>0)&(a!=256)
  print(i,a.shape,mask.sum())
  z.update({'mask%d'%i:mask,'affine%d'%i:np.array(d.window_transform(w))[:6]})
np.savez_compressed('detail.npz',**z)
