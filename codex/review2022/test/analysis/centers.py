"""Exact native center counts, no lattice approximation, using a WGS84 inverse."""
from plotpoints import *
def count():
 src=[list(tiles(i)) for i in range(4)]
 out=[]
 for p in points():
  lon=p['lon'];lat=p['lat']
  for i,name in enumerate(names):
   # The entire disk lies inside every Go Phoenix TIFF for the selected cases.
   n=0
   for x0,y0,dx,dy,mask in src[i]:
    if lon+.002<x0 or lon-.002>x0+mask.shape[1]*dx or lat-.002>y0 or lat+.002<y0-mask.shape[0]*dy:continue
    X=x0+(np.arange(mask.shape[1])+.5)*dx;Y=y0-(np.arange(mask.shape[0])+.5)*dy
    ix=abs(X-lon)<.002;iy=abs(Y-lat)<.002;xx,yy=np.meshgrid(X[ix],Y[iy])
    d=geo.inv(xx,yy,np.full_like(xx,lon),np.full_like(xx,lat))[2]
    n+=np.count_nonzero((d<=100)&mask[np.ix_(iy,ix)])
   h=headers[str(i)];dx=h['dx'];dy=h['dy']
   x=h['x']+dx*(np.floor((lon-h['x'])/dx)+.5+np.arange(-28,29))
   y=h['y']-dy*(np.floor((h['y']-lat)/dy)+.5+np.arange(-28,29))
   xx,yy=np.meshgrid(x,y)
   d=geo.inv(xx,yy,np.full_like(xx,lon),np.full_like(xx,lat))[2]
   full=(d<=100)&(xx>h['x'])&(yy<h['y'])&(xx<h['x']+h['w']*dx)&(yy>h['y']-h['h']*dy)
   assert n<=full.sum()
   out.append(dict(id=p['id'],layer=name,inside=full.sum(),positive=n))
 save('centers',out)
if __name__=='__main__':count()
