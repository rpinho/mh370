from pathlib import Path
import struct,zipfile
import pyproj,shapely as sh
from scipy.spatial import cKDTree
import numpy as np
G=pyproj.Geod(ellps='WGS84')
T=pyproj.Transformer.from_crs(4979,4978,always_xy=True)
def parts(infile):
 with zipfile.ZipFile('raw/'+infile)as z:
  name=next(n for n in z.namelist()if n.endswith('.shp'))
  assert 'WGS' in z.read(name[:-4]+'.prj').decode()
  b=z.read(name)
 assert struct.unpack('>i',b[:4])[0]==9994
 index=100
 while index<len(b):
  n,k=struct.unpack_from('>ii',b,index)
  start=index+8;index=start+2*k
  kind,x,y,X,Y,p,L=struct.unpack_from('<i4dii',b,start)
  assert kind in (3,5)
  if x>61 or y>-8 or X<29 or Y<-28:continue
  seq=np.frombuffer(b,'<i4',p,start+44)
  q=np.frombuffer(b,'<f8',L*2,start+44+4*p).reshape(-1,2)
  for points in np.split(q,seq[1:]):
   if len(points)<3: continue
   yield sh.LineString(points)
def resolve(source='gshhg_high.zip'):
 lines=list(parts(source));islands={}
 for name,center in [('Reunion',(55.53,-21.12)),('Mauritius',(57.55,-20.28)),('Madagascar',(46.8,-19))]:
  island=next((l for l in sorted(lines,key=lambda x:x.length,reverse=True)if l.is_closed and sh.Polygon(l).contains(sh.Point(*center))),None)
  islands[name]=island
 clip=sh.box(30,-26.85,41,-10.5)
 islands['Mozambique']=sh.union_all([l&clip for l in lines if l.length>20 and l.intersects(clip)])
 return islands
if __name__=='__main__':
 for f in ['gshhg_high.zip','coast.zip']:
  for name,v in resolve(f).items():print(f,name,None if v is None else (v.bounds,v.length,sh.get_num_coordinates(v)))
def xyz(p):return np.array(T.transform(p[:,0],p[:,1],np.zeros(len(p)))).T/1000
def d_geo(a,b):
 return G.inv(a[:,0],a[:,1],b[:,0],b[:,1])[2]/1000
def distance(points,coast):
 # Use a chord KD-tree to select nearest sampled coastal node, then measure WGS84.
 xy=np.array(coast.segmentize(.004).coords)if coast.geom_type=='LineString'else sh.get_coordinates(coast.segmentize(.004))
 idx=cKDTree(xyz(xy)); x,y,X,Y=coast.bounds
 sel=(points[:,0]>x-2.5)&(points[:,0]<X+2.5)&(points[:,1]>y-2.5)&(points[:,1]<Y+2.5)
 pts=points[sel];j=idx.query(xyz(pts))[1]
 q=np.full(len(points),np.inf);q[sel]=d_geo(pts,xy[j])
 return q
