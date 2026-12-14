from pathlib import Path
import numpy as np,sys
sys.path.insert(0,'../../simmap/src')
from geo import contours,terms,closest,g,test
sys.path.insert(0,'<local>/mh370_drift_bayesian')
from src.config import ARC_LONS as lon,ARC_LATS as lat
test()
q=contours(lat,0,0,'hermite',18400)
r=contours(lat,10000,0,'hermite',18400)
s=contours(lat,10000,0,'hermite',18422)
def offset(d):
 return g.fwd(q,lat,np.full(len(q),90.),np.full(len(q),d))[0]
fixed=[q,r,s,offset(-25000),offset(25000)]
dist=np.array([closest(x,y)/1000 for x,y in zip(lon,lat)])
for k,x in enumerate([q,r,s]):
 h=[0,10000,10000][k];t=[18400,18400,18422][k]
 assert np.max(abs(terms(x,lat,h,0,'hermite')[0]-t))<1e-6
 assert np.max(abs(x-contours(lat,h,0,'linear',t)))<.0001
same=g.inv(q,lat,lon,lat)[-1]/1000
assert np.all(dist<=same)
print('km',dist.min(),dist.max(),same.min(),same.max())
np.savetxt('geometry.csv',np.stack([lat,lon,*fixed,dist,same],axis=1),fmt='%.10f',delimiter=',',header='lat,proxy,sea,high,alternate,west,east,perpendicular,parallel',comments='')
