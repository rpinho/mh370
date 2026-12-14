"""Manual graticule on the original 2018 Malaysian Update 18 Site 2 chart."""
import numpy as np, shapely as s, pymupdf, pyproj
from hashlib import sha256
fig=pymupdf.open('u18.pdf').extract_image(31)
assert (fig['width'],fig['height'])==(610,442)
print('Diagram 2 Site 2 SHA256',sha256(fig['image']).hexdigest())
# Crosshair centers, read from the original JPEG, x right y down.
pixels=np.array([(40,111),(189,107.5),(338,105.5),(487,103),
                 (44.5,232),(194,229),(342,226.5),(491,224)])
ll=np.array([(i,j) for j in [-31.5,-32] for i in [95.5,96,96.5,97]])
vertices=np.array([(43,261),(311,32),(568,186),(300,415)])
for lat,lon in [(-32.6388,97.3478),(-31.6801,95.7251)]:
 tr=pyproj.Transformer.from_crs(4326,f'+proj=aeqd +lon_0={lon} +lat_0={lat} +ellps=WGS84 +units=m',always_xy=True)
 metric=np.array(tr.transform(*ll.T)).T
 def fit(px):
  a=np.c_[px,np.ones(len(px))]
  coeff=np.linalg.lstsq(a,metric,rcond=None)[0]
  return coeff,np.sqrt(np.mean(np.sum((a@coeff-metric)**2,axis=1)))
 coeff,rms=fit(pixels)
 chart=s.Polygon(np.c_[vertices,np.ones(4)]@coeff)
 disk=s.Point(0,0).buffer(18520,quad_segs=512)
 print(lat,lon,'fit rms m',rms,'edge km',chart.distance(s.Point(0,0))/1e3,'disk %',100*disk.intersection(chart).area/disk.area)
 assert rms<550
 # Test original shading directly at native pixels. No interpolation of dark boundary lines.
 import io
 from PIL import Image
 rgb=np.asarray(Image.open(io.BytesIO(fig['image'])),float)
 sample=rgb[117:135,280:320].reshape(-1,3)
 color=np.median(sample,axis=0)
 yy,xx=np.indices(rgb.shape[:2])
 xy=np.stack([xx,yy,np.ones_like(xx)],axis=-1)@coeff
 near=np.sum(xy**2,axis=2)<=18520**2
 if near.any():
  d=np.linalg.norm(rgb-color,axis=2)
  print('pixels',near.sum(),'reference',color,'fraction % at RGB radii 5,10,15,20',*[round(100*(d[near]<r).mean(),3) for r in (5,10,15,20)])
