import shapefile,io,zipfile,numpy as np,shapely as sh
from pathlib import Path
from pyproj import Geod
g=Geod(ellps='WGS84')
def run():
 z=zipfile.ZipFile('../raw/gsh2')
 r=shapefile.Reader(**{k:io.BytesIO(z.read('GSHHS_shp/f/GSHHS_f_L1.'+k)) for k in ('shp','shx','dbf')})
 box=(103,-44,133,-10);a=[];L=[]
 for q in r.iterShapes(bbox=box):
  x=np.array(q.points)
  if len(x)<=2:continue
  p=sh.Polygon(x)
  if not p.is_valid:p=sh.make_valid(p)
  if not p.intersects(sh.box(*box)):continue
  if p.area>20:print(q.oid,p.bounds,p.area,len(x))
  if not p.intersects(sh.box(105,-41,131,-12)):continue
  if p.bounds[3]>-11 and p.area<100:continue
  assert len(q.parts)==1 and np.array_equal(x[0],x[-1])
  a.append(x);L.append(p.area)
 ind=np.argsort(L)[::-1]
 print(len(a),[len(a[i]) for i in ind[:5]],sorted(L)[-5:])
 np.save('pts.npy',np.concatenate([a[i]for i in ind]));np.save('lengths.npy',np.array([len(a[i]) for i in ind]))
 Path('LICENSE.txt').write_bytes(z.read('LICENSE.TXT'))
 # Verify the original release notes and store a reference to the upstream file.
 import hashlib
 note=z.read('README.TXT')
 if hashlib.sha256(note).hexdigest()!='8c83b0d9e861c3cf9390ccfcc28d57dd484b192e1767524e094c988ee9f84ac7':
  raise ValueError('unexpected upstream release notes')
 Path('source.txt').write_bytes(b'GSHHG 2.3.7 source notes are README.TXT in the pinned gsh2 archive.\nhttps://github.com/GenericMappingTools/gshhg-gmt/releases/tag/2.3.7\nSHA-256 8c83b0d9e861c3cf9390ccfcc28d57dd484b192e1767524e094c988ee9f84ac7\n')
if __name__=='__main__':run()
