import north as n
from index import *
import pyproj
a,b=92.62271,-34.78569
g=pyproj.Geod(ellps='WGS84')
for i in (1,0,2):
 n.coords=coords;r=n.locate(i);n.coords={'C':(a,b)}
 z,x,y=n.stitch(r,2200)
 print('point',z[np.argmin(abs(y-b)),np.argmin(abs(x-a))])
 ii,jj=np.nonzero((z>0)&(z<256))
 if len(ii):
  d=g.inv(np.full(ii.shape,a),np.full(ii.shape,b),x[jj],y[ii])[2]
  k=d.argmin()
  print('closest',d[k],x[jj[k]],y[ii[k]],z[ii[k],jj[k]])
  print([(m,(d<=m).sum()) for m in (500,1000,1500,2000,2500)])
 if i==1:np.savez_compressed('extra.npz',x=x,y=y,z=z)
