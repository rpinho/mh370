import numpy as np,rasterio as r
from rasterio.features import geometry_mask,geometry_window
from rasterio.warp import transform_geom
from shapely.geometry import Polygon,mapping
g=np.load('../../markgrid/src/raw/master_grid_2x2nm.npz')
grid=np.stack([g[k]for k in ['lon_grid','lat_grid']],2).astype(float)
q=sum(grid[i:i+429,j:j+109]for i in range(2)for j in range(2))/4
def poly(i,j):
 a,b=i-1,j-1
 return Polygon([q[a,b],q[a+1,b],q[a+1,b+1],q[a,b+1]])
def sample(ds,p):
 geom=transform_geom(4326,ds.crs,mapping(p))
 w=geometry_window(ds,[geom])
 z=ds.read(1,window=w)
 m=geometry_mask([geom],z.shape,ds.window_transform(w),invert=True)
 return z,m,w
blocks=[(45,9),(44,9),(46,9),(43,8),(39,8)]
gp=r.open('../../surveygap/raw/gp.tif')
dh=r.open('../../turncomplete/raw/dhj_full.tif')
bath=r.open('../../records/grid.tif')
if __name__=='__main__':
 for i,j in blocks:
  for ds in [gp,dh,bath]:
   masks=[]
   for a in range(i*5,i*5+5):
    for b in range(j*5,j*5+5):
     z,m,w=sample(ds,poly(a,b))
     masks.append(np.mean((z[m]>-10000)if ds==bath else (z[m]>0)&(z[m]!=256)))
   print(i,j,ds.name,np.mean(masks),np.round(np.array(masks).reshape(5,5),3),flush=True)
