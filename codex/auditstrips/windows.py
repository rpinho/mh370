import hashlib,sys,rasterio as r,numpy as np
from rasterio.windows import Window
from pyproj import Geod
with open(sys.argv[1],'rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()=='2d645bb83c4608d721b708b2a96093286c006ccf9219b2a43d307afe9b2858f1'
d=r.open(sys.argv[1]); g=Geod(ellps='WGS84')
for id,lon,lat in [(34,93.23008,-34.67144),(36,93.24139,-34.65524),(41,93.14575,-34.74782),(38,93.22216,-34.68492)]:
 row,col=d.index(lon,lat)
 w=Window(col-520,row-520,1040,1040)
 a=d.read(1,window=w)
 t=d.window_transform(w);i,j=~t*(lon,lat)
 sx=g.inv(lon,lat,lon+t.a,lat)[-1]
 sy=g.inv(lon,lat,lon,lat+t.e)[-1]
 np.savez_compressed('map%d.npz'%id,a=a,meta=[i-.5,j-.5,sx,sy])
 print(id,i,j,sx,sy,np.mean(a==0))
