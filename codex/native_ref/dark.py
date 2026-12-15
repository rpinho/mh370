import numpy as np,csv
from scipy.ndimage import label
from pyproj import Geod
from pathlib import Path
d=Path('../powernative')
if not (d/'native.npz').exists():d=Path('../../powernative/src')
a=np.load(d/'native.npz');z=a['pixels'];xy=a['xy'].astype(int)
left,top,dx,dy=a['ref']
r=list(csv.DictReader(open(d/'mapped.csv')))
points=np.array([[float(i['lon']),float(i['lat'])] for i in r])
g=Geod(ellps='WGS84')
for thr in [80,100,120]:
 groups=[];coords=set()
 for i,q in enumerate(z):
  m,n=label(q<thr,np.ones((3,3)))
  for j in range(1,n+1):
   y,x=np.where(m==j)
   u,v=(xy[i]+np.array([x-50,y-50]).T).T
   coords.update(zip(u,v))
   if len(u)<20:continue
   lon,lat=left+dx*(u+.5),top-dy*(v+.5)
   pp=np.broadcast_to(points[:,None,:],(105,len(x),2))
   dist=g.inv(pp[:,:,0].flatten(),pp[:,:,1].flatten(),np.tile(lon,105),np.tile(lat,105))[2].reshape(105,-1)
   ix=np.unravel_index(dist.argmin(),dist.shape)
   groups.append((len(u),i,round(float(dist.min()),2),int(ix[0]),round(float(dist[i].min()),2),int(x.min()),int(x.max()),int(y.min()),int(y.max())))
 print('threshold',thr,'unique pixels',len(coords),'components >=20',len(groups),sorted(groups,reverse=True)[:10])
