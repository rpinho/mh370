import numpy as np, shapely as sp, zipfile,struct
from scipy.spatial import cKDTree
from pyproj import Geod,Transformer
geo=Geod(ellps='WGS84')
centers={'R':(55.53,-21.12),'M':(57.55,-20.28)}
def coords():
 # parse polygon exterior, avoiding lossy conversion
 with zipfile.ZipFile('../../flapcoastref/src/raw/gsh.zip') as z:
  assert b'Version 2.3.7' in z.read('README.TXT')
  shp=z.read('GSHHS_shp/f/GSHHS_f_L1.shp')
 pos=100;found={}
 while pos<len(shp):
  k,size=struct.unpack_from('>ii',shp,pos)
  rec=pos+8;pos=rec+2*size
  shape,x0,y0,x1,y1,parts,n=struct.unpack_from('<i4d2i',shp,rec)
  if x1<54 or x0>59 or y0>-18 or y1<-23:continue
  for name,(xx,yy)in centers.items():
   if x0<=xx<=x1 and y0<=yy<=y1:
    assert name not in found and parts==1 and shape==5
    p=np.frombuffer(shp,dtype='<f8',offset=rec+48,count=n*2).reshape(-1,2).copy()
    assert sp.Polygon(p).contains(sp.Point(xx,yy)) and np.allclose(p[0],p[-1])
    found[name]=p
 assert len(found)==2
 return found
def dist(p,q):
 x,y=np.broadcast_arrays(np.asarray(p),np.asarray(q))
 return geo.inv(*x.T,*y.T)[2] / 1000.
ecef=Transformer.from_crs('EPSG:4979','EPSG:4978',always_xy=True)
def xyz(p):
 return np.array(ecef.transform(*p.T,np.zeros(len(p)))).T
class Shore:
 def __init__(self,p,c):
  self.center=c
  tr=Transformer.from_crs(4326,f'+proj=aeqd +lat_0={c[1]} +lon_0={c[0]} +datum=WGS84',always_xy=True)
  self.project=lambda q: np.array(tr.transform(*q.T)).T
  self.poly=sp.Polygon(self.project(p))
  assert self.poly.is_valid and 1.5e9<self.poly.area<3e9
  # independent dense polyline, 20m maximum nominal spacing
  n=np.maximum(1,np.ceil(dist(p[:-1],p[1:])*1000/20)).astype(int)
  self.dense=np.vstack([a+((b-a)*np.arange(k)[:,None]/k)for a,b,k in zip(p[:-1],p[1:],n)])
  self.tree=cKDTree(xyz(self.dense))
 def km(self,q):
  points=sp.points(self.project(q))
  m=sp.distance(points,self.poly.exterior)
  return np.where(sp.contains(self.poly,points),-m,m)/1000.
 def verify(self,q):
  idx=self.tree.query(xyz(q),k=5)[1]
  m=np.min([dist(q,self.dense[t])for t in idx.T],axis=0)
  return np.abs(m-np.abs(self.km(q)))
def shores():return {k:Shore(p,centers[k])for k,p in coords().items()}
if __name__=='__main__':
 for k,s in shores().items():print(k,s.poly.area/1e6,len(s.dense),s.km(np.array([centers[k],(56.5,-20.5)])))
