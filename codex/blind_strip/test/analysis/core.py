from pathlib import Path
import csv,hashlib,json,os
import numpy as np
import pyproj
from scipy import ndimage as nd
os.chdir(Path(__file__).resolve().parent)
root=Path.cwd().parent.parent
data=Path('data')
labels=list(csv.DictReader(open(data/'labels.csv')))
h=json.load(open(data/'headers.json'))['3']
def digest(v):return hashlib.sha256(v).hexdigest()
def write(name,rows):
 with open(name+'.csv','w') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def read(name):return list(csv.DictReader(open(name+'.csv')))
geo=pyproj.Geod(ellps='WGS84')
utm=pyproj.Transformer.from_crs(4326,32745,always_xy=True)
web=pyproj.Transformer.from_crs(4326,3857,always_xy=True)
q=np.array([utm.transform(float(p['lon']),float(p['lat'])) for p in labels])
center=q.mean(0)
u=np.linalg.svd(q-center,full_matrices=False)[2][0]
if u[0]>0:u=-u
v=np.array([-u[1],u[0]])
origin=center+u*((q[0]-center)@u)
def stations():
 for start,end,tag in [(32,72,'train'),(8,24,'NE'),(80,96,'SW')]:
  for km in range(start,end+1):yield km,tag
def coords(km,along,across):
 loc=origin+u*(km*1000+along[...,None])+v*across[...,None]
 return utm.transform(*loc.transpose(-1,*range(loc.ndim-1)),direction='INVERSE')
def rc(lon,lat):
 col=np.floor((lon-h['x'])/h['dx']).astype(int)
 row=np.floor((h['y']-lat)/h['dy']).astype(int)
 return row,col,(row//512)*h['cols']+col//512
Z=np.arange(-8400+2.5,8400,5.)
T=np.arange(-200+2.5,200,5.)
# Need 80 m half-width beyond the centre of the outer flank.
Z=np.arange(-8480+2.5,8480,5.)
def terrain(km,offsets):
 with np.load(data/'terrain.npz') as ds:
  x,y,z=ds['x'+str(km)],ds['y'+str(km)],ds['z'+str(km)]
 sx,sy=np.median(np.diff(x)),abs(np.median(np.diff(y)))
 H=np.array([[-1.,0,1],[-2.,0,2],[-1.,0,1]])/8
 slope=np.rad2deg(np.arctan(np.hypot(nd.correlate(z,H)/sx,nd.correlate(z,H.T)/sy)))
 out=[]
 for offset in offsets:
  # x,y are local metric east and north in Web Mercator axes
  lon,lat=coords(km,np.array(0.),np.array(offset))
  a,b=web.transform(lon,lat)
  a0,b0=web.transform(*coords(km,np.array(0.),np.array(0.)))
  scale=sx/150
  a=(a-a0)*scale;b=(b-b0)*scale
  i,j=np.searchsorted(-y,-b),np.searchsorted(x,a)
  r=slice(max(0,i-4),i+4);c=slice(max(0,j-4),j+4)
  inside=np.hypot(x[c]-a,y[r,None]-b)<=300
  dep=z[r,c][inside];sl=slope[r,c][inside]
  if len(dep)>=12 and np.isfinite(dep).all() and np.isfinite(sl).all():out.append([-np.median(dep),np.median(sl)])
  else:out.append([np.nan,np.nan])
 return np.array(out)
