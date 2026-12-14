from early import *
from pyproj import Transformer
from pathlib import Path
from PIL import Image
import shapely as s,json
N=Path('../../marknav/src')
image=np.array(Image.open(N/'hes69.jpeg'),float)
fit=json.load(open(N/'registered.json'))
tr=Transformer.from_crs(4326,32746,always_xy=True)
q=s.union_all([s.geometry.shape(f['geometry'])for f in json.load(open('../../marknewcoverage/src/oi-2018-coverage-traced.geojson'))['features'] if f['properties']['kind']=='covered'])
import csv
results=[]
for i,j in blocks:
 x,y=grid[5*i:5*i+5,5*j:5*j+5].reshape(-1,2).T
 e,n=tr.transform(x,y)
 laea=Transformer.from_crs(4326,f'+proj=aeqd +lon_0={x[12]} +lat_0={y[12]} +ellps=WGS84 +units=m',always_xy=True)
 p=s.transform(s.segmentize(q,.001),laea.transform,interleaved=False)
 print(i,j,'trace centers',s.contains_xy(q,x,y).sum(),'edge km',p.boundary.distance(s.Point(0,0))/1000)
 for label,m in fit.items():
  u,v=np.rint(np.c_[e/1000,n/1000,np.ones(25)]@m).astype(int).T
  z=image[v,u]
  gray=(np.ptp(z,axis=1)<33)&(z.mean(1)>=65)&(z.mean(1)<=140)
  green=np.linalg.norm(z-[20,149,108],axis=1)<40
  print(label,'gray',gray.sum(),'green',green.sum())

 o=s.Point(0,0)
 clip=p.intersection(o.buffer(30000))
 variants=[clip.buffer(-3000),clip,clip.buffer(3000)]
 for piece in variants:s.prepare(piece)
 assert not clip.covers(o)
 for a,b in np.ndindex(5,5):
  u,v=i*5+a,j*5+b
  cell=poly(u,v)
  bounds=s.transform(cell,laea.transform,interleaved=False)
  z,m,w=sample(gp,cell)
  k=np.array(cell.exterior.coords)[:4]
  xx,yy=np.meshgrid((np.arange(160)+.5)/160,(np.arange(160)+.5)/160)
  dx,dy=xx.ravel()[:,None],yy.ravel()[:,None]
  X,Y=((1-dx)*(1-dy)*k[0]+dx*(1-dy)*k[1]+dx*dy*k[2]+(1-dx)*dy*k[3]).T
  cols,rows=~gp.window_transform(w)*(X,Y)
  val=z[np.floor(rows).astype(int),np.floor(cols).astype(int)]
  visible=(val>0)&(val!=256)
  pos=laea.transform(X,Y)
  d=dict(i=i,j=j,u=u,v=v,gp=visible.mean())
  for name,shape in zip(['shrink','nominal','expand'],variants):
   yes=s.contains_xy(shape,*pos)
   d[name]=yes.mean()
   d[name+'_union']=(yes|visible).mean()
   d[name+'_overlap']=(yes&visible).mean()
   assert abs(yes.mean()-shape.intersection(bounds).area/bounds.area)<.006
  results.append(d)
 print('GP + trace unions',*[np.mean([x[name+'_union'] for x in results[-25:]]) for name in ('shrink','nominal','expand')],'trace nominal',np.mean([x['nominal'] for x in results[-25:]]))
with open('trace.csv','w')as f:
 w=csv.DictWriter(f,results[0].keys(),lineterminator='\n')
 w.writeheader()
 w.writerows(results)
