from inputs import *
import rasterio as rio
import shapely as sh,json
from rasterio.features import geometry_window,geometry_mask
from scipy import ndimage as ndi
from pathlib import Path
def hit(z):return (z>0)&(z!=256)
geo=Geod(ellps='WGS84')
D=json.load(open('../../markleverage/src/witnesses.geojson'))
ds=[rio.open(f)for f in ['../../surveygap/raw/gp.tif','../raw/phase0.tif','../raw/phase1.tif','../../turncomplete/raw/dhj_full.tif']]
assert all(r.crs.to_epsg()==4326 for r in ds)
def clip(r,poly):
 w=geometry_window(r,[poly])
 m=geometry_mask([poly],(int(w.height),int(w.width)),r.window_transform(w),invert=True)
 return w,m
def overlap(r,X,Y):
 x,y=~r.transform*(X,Y)
 a,b=np.floor(x).astype(int),np.floor(y).astype(int)
 p,q=a.min()-1,b.min()-1
 assert min(p,q)>0 and a.max()+1<r.width and b.max()+1<r.height
 z=r.read(1,window=rio.windows.Window(p,q,a.max()+2-p,b.max()+2-q))
 x=a-p;y=b-q
 base=hit(z[y,x]);hi=base.copy();lo=base.copy()
 for i,j in np.ndindex(3,3):
  t=hit(z[y+i-1,x+j-1])
  hi|=t;lo&=t
 return base,lo,hi
def evaluate(poly,r,others,label):
 w,m=clip(r,poly)
 T=r.window_transform(w)
 gaps=m & ~hit(r.read(1,window=w))
 y,x=np.where(gaps)
 start=len(y)
 print(label,'pixels',m.sum(),'base missing',start,flush=True)
 if not start:return
 X,Y=T*(x+.5,y+.5)
 cumulative=np.zeros((3,start),bool)
 for name,other in others:
  data=overlap(other,X,Y)
  cumulative|=np.stack(data)
  print('added',name,data[0].sum(),'remaining',(~cumulative[0]).sum(),flush=True)
  sub=np.linspace(0,start-1,min(start,4096),dtype=int)
  check=hit(np.array([v[0]for v in other.sample(zip(X[sub],Y[sub]))]))
  assert np.array_equal(check,data[0][sub])
 gaps[y,x]=~cumulative[0]
 remain=(~cumulative).sum(1)
 assert remain[2]<=remain[0]<=remain[1]
 print('blank lower,observed,upper',*remain[[2,0,1]],'union fraction',1-remain[0]/m.sum(),flush=True)
 res=[]
 if gaps.any():
  edge=m&~ndi.binary_erosion(m)
  a,n=ndi.label(gaps,structure=np.ones((3,3),int))
  counts=np.bincount(a.ravel())[1:]
  boxes=ndi.find_objects(a)
  print('components',n,'edge components',sum(np.unique(a[edge])>0),'largest px',counts.max(),flush=True)
  for idx in np.argsort(-counts):
   if counts[idx]<4:break
   box=boxes[idx];cur=a[box]==idx+1
   edt=ndi.distance_transform_edt(np.pad(cur,1))[1:-1,1:-1]
   v,u=np.unravel_index(edt.argmax(),cur.shape)
   lon,lat=T*(u+box[1].start+.5,v+box[0].start+.5)
   res.append([idx+1,counts[idx],int((edge[box]&cur).any()),edt.max(),lat,lon])
  print('widest',max(res,key=lambda x:x[3],default=None))
  write(label,'id missing_pixels touches_edge max_edt_px lat lon',res)
 return res
for name in ['strip_flip','full_common']:
 poly,=[sh.geometry.shape(f['geometry'])for f in D['features']if f['properties']['name']==name]
 result=evaluate(poly,ds[0],zip(['auv','tow','dhj'],ds[1:]),'union_'+name)
 interior=[row for row in result if not row[2]]
 if interior:
  _,_,_,radius,lat,lon=max(interior,key=lambda r:r[3])
  roi=sh.box(lon-.005,lat-.004,lon+.005,lat+.004)
  print('grid sensitivity box at widest interior circle',lon,lat)
  for i in [0,1]:
   evaluate(roi,ds[i],[(k,r)for k,r in enumerate(ds) if i!=k],f'check_{name}_{i}')
north=np.gradient(g.la);east=np.gradient(g.lo)*np.cos(np.deg2rad(g.la));norm=np.hypot(north,east)
i,j=np.mgrid[210:221,38:49]
s,d=np.meshgrid(.1+np.arange(10)*.2,.1+np.arange(10)*.2)
ss,dd=g.s[i][...,None]+s.ravel(),g.d[j][...,None]+d.ravel()
y=np.interp(ss,g.dist,g.la)
Y=y-dd*np.interp(ss,g.dist,east/norm)/60
X=np.interp(ss,g.dist,g.lo)+dd*np.interp(ss,g.dist,north/norm)/60/np.cos(np.deg2rad((y+Y)/2))
obs=[overlap(r,X,Y)[0]for r in ds]
assert np.array_equal(obs[0][1:9,1:9],np.load('observed.npy')[0])
v=np.logical_or.reduce(obs)
np.save('full22.npy',v)
print('native 16 and 22 sample counts',v[1:9,1:9].sum(),v.sum(),v.size)
