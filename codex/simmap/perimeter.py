from native import *
from scipy import ndimage as nd
from scipy.interpolate import CubicSpline
from pyproj import Transformer
P=(93.20250324,-34.5612907)
def testgeom():
 # closest at all pixels in full native cutouts via three distinct point-center conventions
 for k,(L,T,dx,dy,z)in enumerate(load()):
  i,j=np.where(z>0);b=(((L+j*dx-P[0])*85000)**2+((T-i*dy-P[1])*109000)**2<1800**2)
  i=i[b];j=j[b]
  if not len(j):print('no close pixels',k);continue
  for offset in [.5,0,1]:
   x=L+(j+offset)*dx;y=T-(i+offset)*dy
   d=g.inv(*np.broadcast_arrays(*P,x,y))[2]
   print('native',k,offset,len(d),min(d),sum(d<=1000))
 # center topology approximate, using snapped masks
 for step in [5.,3.]:
  east=np.arange(-2600,2600,step)
  xx,yy=np.meshgrid(east,east)
  x=P[0]+xx/91780;y=P[1]+yy/110930
  sigma=(step*110930/110930,step)
  z=pixel(x,y)
  b=~np.any(z,axis=-1)
  A,n=nd.label(b,np.ones((3,3)))
  patch=A==A[len(east)//2,len(east)//2]
  d=nd.distance_transform_edt(b,sampling=sigma)
  print('grid',step,'hits border',np.any(patch[[0,-1]])or np.any(patch[:,[0,-1]]),'area',patch.sum()*step**2/1e6,'max radius',d[patch].max(),'max near',d[xx**2+yy**2<=500**2].max(),'bbox',xx[patch].min(),xx[patch].max(),yy[patch].min(),yy[patch].max())
 a=outlines('areas');o=outlines('oi_coverage')
 from shapely import transform
 tr=Transformer.from_crs(4326, f'+proj=aeqd +lon_0={P[0]} +lat_0={P[1]} +ellps=WGS84 +units=m',always_xy=True)
 for geometry,i in [(a,1),(a,6),(a,25),(o,0),(o,6),(o,7)]:
  z=geometry[i]
  print('polygon',('web' if geometry is a else 'other'),i,inside(z,*P),transform(z.boundary if z.geom_type!="LineString"else z,tr.transform,interleaved=False).distance(shp.Point(0,0)))
def explore():
 out=[]
 for k,p in data():
  if k not in [3,4,5]:continue
  for m in ['s1','s2','s4','pch','cub']:
   f,v,a,b=curve(p,m)
   lo,hi={3:(541,551),4:(406,415),5:(1865,1875)}[k]
   hi=min(hi,b-delay)
   for sign in (1,-1):
    def model(z,ep):
     t,ang=z
     u=f(t+np.arange(2)*delay);u[:,:2]-=p[-1,:2]
     vel=v(t+np.arange(2)*delay)
     bt,hz=exact(*P,rotate(u,ang,sign)[None],rotate(vel,ang,sign)[None],ep)
     return bt[0],hz[0]
    def fn(z):
     B,F=model(z,'hermite')
     return max(freq(F,F,True),25*(abs(margins(B)).max()-1))
    res=differential_evolution(fn,[(lo,hi),(0,360)],seed=12,popsize=8,maxiter=30,tol=.0001,polish=False)
    for ep in ['hermite','linear']:
     B,F=model(res.x,ep)
     out.append(dict(k=k,m=m,ep=ep,sign=sign,t=res.x[0],theta=res.x[1],z=abs(margins(B)).max(),ordinary=freq(F,F,True),weak=freq(F,F),b0=B[0],b1=B[1],f0=F[0],f1=F[1]))
 save('fits',out)
 for k in [3,4,5]:
  print('narrow',k,min((max(q['ordinary'],25*(q['z']-1)),q['m'],q['sign'],q['ep'])for q in out if q['k']==k))
if __name__=='__main__':testgeom();explore()
