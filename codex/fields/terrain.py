"""Coarse Phase 1 relief. Source 150 m Web Mercator grid, not object-scale sounding."""
from revisit import *
from tags import pages
from functools import lru_cache
def extract():
 path=home.parent/'records'/'grid'
 d=path.with_suffix('.tif').read_bytes()
 T=next(pages(str(path)))
 assert T[259][0]==8 and T[317][0]==1 and T[339][0]==3 and T[322][0]==512
 assert b'Pseudo-Mercator' in bytes(T[34737])
 x0,y0=T[33922][3:5];p=T[33550][0];n=(int(T[256][0])+511)//512
 tr=pyproj.Transformer.from_crs(4326,3857,always_xy=True)
 @lru_cache(maxsize=64)
 def tile(b):
  off,size=int(T[324][b]),int(T[325][b])
  return np.frombuffer(zlib.decompress(d[off:off+size]),dtype='<f4').reshape((512,512))
 crops={}
 for name,(x,y,a) in {**contacts,**dict(selected())}.items():
  e,f=tr.transform(x,y);i=((e-x0)//p+np.arange(-14,15)).astype(int);j=((y0-f)//p+np.arange(-14,15)).astype(int)
  z=np.array([[tile(v//512*n+u//512)[v%512,u%512] for u in i] for v in j])
  z[z< -1e30]=np.nan
  lon,lat=tr.transform(x0+(i+.5)*p,y0-(j+.5)*p,direction='INVERSE')
  X=(lon-x)*geo.inv(x,y,x+.001,y)[2]/.001
  Y=(lat-y)*geo.inv(x,y,x,y+.001)[2]/.001
  crops[name]=np.vstack([X,Y,z])
 np.savez_compressed('relief.npz',**crops)
def report():
 rows=[]
 with np.load('relief.npz') as data:
  for name in data.files:
   m=data[name];X,Y=m[:2];z=m[2:]
   r=np.hypot(X,Y[:,None]);row=dict(name=name,center=round(-z[14,14],1))
   slope=np.rad2deg(np.arctan(np.hypot(nd.sobel(z,0)/(8*(Y[0]-Y[1])),nd.sobel(z,1)/(8*(X[1]-X[0])))))
   for rad in (300,500,1000):
    h=z[r<=rad];s=slope[r<=rad]
    row['valid'+str(rad)]=np.isfinite(h).sum()
    row['range'+str(rad)]=round(np.nanmax(h)-np.nanmin(h),1)
    row['slopeMed'+str(rad)]=round(np.nanmedian(s),2)
    row['slope95_'+str(rad)]=round(np.nanpercentile(s,95),2)
   rows.append(row)
 save('terrain',rows)
if __name__=='__main__':
 if not Path('relief.npz').exists():extract()
 report()
