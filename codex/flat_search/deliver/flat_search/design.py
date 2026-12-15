"""Input metadata only. No native sonar or bathymetry samples opened here."""
import numpy as np,json,csv,hashlib,os,sys
from pathlib import Path
from scipy.spatial import cKDTree
import pyproj
home=Path(__file__).resolve().parent
os.chdir(home)
root=home.parent
sys.path[:0]=[str(root/'north'),str(root/'timing')]
from index import Raster,idx
from timing import Case,nearest,pair
from functools import lru_cache
@lru_cache(None)
def raster(i):
 os.chdir(root/'north')
 try:return Raster(i,0)
 finally:os.chdir(home)
geo=pyproj.Geod(ellps='WGS84')
def xy(r,b):
 return r.left+((b%r.cols)*512+256)*r.dx,r.top-((b//r.cols)*512+256)*r.dy
def split(k):return tuple(map(int,k.stem.split('_')))
def references():
 src=root/'fields'/'tiles'
 return sorted(split(p) for p in src.glob('*.npy'))
def design():
 old=references()
 prior=np.array([xy(raster(i),b) for i,b in old if i<3])
 archive=np.array([t['geometry']['coordinates'] for t in json.load(open(root/'contacts'/'p2.geojson'))['features']])
 historical=np.vstack([archive,np.array([(92.69278,-34.81045),(92.70389,-34.81773),(91.24056,-35.69682),(92.435,-35.87045)])])
 r=raster(1)
 d=r.p[325];b=np.flatnonzero(d>10000)
 lon,lat=xy(r,b)
 u=(lat>=-36)&(lat<=-35)
 b=b[u];lon=lon[u];lat=lat[u]
 tr=pyproj.Transformer.from_crs(4326,'+proj=aeqd +lon_0=92 +lat_0=-35.5 +datum=WGS84 +units=m',always_xy=True)
 transform=lambda x,y:np.column_stack(tr.transform(x,y))
 qq=transform(lon,lat)
 q=Case()
 sy=np.arange(-37,-34,.001);sx=np.array([pair(y,q)[0] for y in sy])
 arc=cKDTree(transform(sx,sy)).query(qq)[0]/1852
 keep=(arc<=15)&(cKDTree(transform(*prior.T)).query(qq)[0]>6500)&(cKDTree(transform(*historical.T)).query(qq)[0]>7500)
 for idx0 in np.flatnonzero(keep):
  j=b[idx0];x=lon[idx0];y=lat[idx0]
  def alt(i):
   a=raster(i);k=idx(a,x,y)
   if k is None:return -1,0,0
   return int(k),int(a.p[324][k]),int(a.p[325][k])
  yield [int(j),x,y,int(j//r.cols),int(r.p[324][j]),int(d[j]),round(arc[idx0],3),*alt(0),*alt(2)]
if __name__=='__main__':
 rows=list(design())
 with open('metadata.csv','w') as f:
  w=csv.writer(f);w.writerow('b lon lat row addr size arc au auoff aulen dh dhoff dhlen'.split());w.writerows(rows)
 for k in sorted(set(x[3] for x in rows)):
  sub=[x for x in rows if x[3]==k]
  print(k,round(-sub[0][2],3),round(sub[0][4]/1e6,1),round(sub[-1][4]/1e6,1),len(sub),sum(x[9]>20000 for x in sub),sum(x[12]>20000 for x in sub),round(np.median([x[8]/1e6 for x in sub]),1))
 print(len(rows))
