"""Native crops from 150 nominal metre COG. Read neighbouring Australian phase 2 mosaics from seabed replay."""
import numpy as np, json,shapely as sh,pyproj,os
from pathlib import Path
from raster import *
s=Path('../seabed').resolve()
here=Path.cwd()
sites={'A':(92.69278,-34.81045),'B':(92.70389,-34.81773),'C':(92.62271,-34.78569),'W':(91.24056,-35.69682),'SE':(92.435,-35.87045)}
if __name__=='__main__':
 t=next(pages('grid'))
 assert t[259][0]==8 and t[317][0]==1 and t[339][0]==3 and t[322][0]==512
 assert b'Pseudo-Mercator' in bytes(t[34737])
 x0,y0=t[33922][3:5]; scale=t[33550][0]
 n=(int(t[256][0])+511)//512
 print('Origin',x0,y0,'grid size',scale)
 data=Path('grid.tif').read_bytes()
 os.chdir(s)
 tr=pyproj.Transformer.from_crs(4326,3857,always_xy=True)
 ras=[Raster(i,3) for i in range(4)]
 gs=[sh.geometry.shape(json.load(open(k+'.geojson'))['features'][0]['geometry']).buffer(0) for k in ['dt','dh','ph']]
 for g in gs:sh.prepare(g)
 for k in ('A','W','SE'):
  x,y=tr.transform(*sites[k])
  i0,j0=int((x-x0)//scale)-256,int((y0-y)//scale)-256
  X=x0+(np.arange(512)+i0+.5)*scale
  Y=y0-(np.arange(512)+j0+.5)*scale
  z=np.full((512,512),np.nan,dtype=np.float32)
  for j in range(j0//512,(j0+511)//512+1):
   for i in range(i0//512,(i0+511)//512+1):
    b=j*n+i
    offset,size=int(t[324][b]),int(t[325][b])
    raw=np.frombuffer(zlib.decompress(data[offset:offset+size]),dtype='<f4').reshape((512,512))
    u,v=i*512-i0,j*512-j0
    z[max(v,0):min(v+512,512),max(u,0):min(u+512,512)]=raw[max(-v,0):min(512-v,512),max(-u,0):min(512-u,512)]
  z[z< -1e30]=np.nan
  print(k,np.nanmin(z),np.nanmax(z),np.isfinite(z).mean(),z[256,256])
  lon,lat=tr.transform(X,Y,direction='INVERSE')
  xy=np.meshgrid(lon,lat)
  pixels=np.stack([r.sample(*xy) for r in ras])
  masks=np.stack([sh.contains_xy(g,*xy) for g in gs])
  np.savez_compressed(here/f'window_{k}.npz',lon=lon,lat=lat,z=z,pixels=pixels,masks=masks)
