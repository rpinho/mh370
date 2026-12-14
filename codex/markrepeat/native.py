from inputs import *
import rasterio as rio,shapely as sh,json
from rasterio.features import geometry_window,geometry_mask
from scipy import ndimage as ndi
from contextlib import chdir
sys.path.insert(0,str(Path('../../seabed').resolve()))
from raster import Raster
def hit(z):return (z>0)&(z!=256)
rng=np.random.default_rng(35731)
z=rng.integers(1,256,(4096,24,24),dtype='uint16')
yy,xx=np.ogrid[:24,:24]
missing=(yy-rng.integers(5,19,(4096,1,1)))**2+(xx-rng.integers(5,19,(4096,1,1)))**2<=rng.integers(1,5,(4096,1,1))**2
assert hit(z).all()
z[missing]=rng.choice([0,256],missing.sum())
assert np.array_equal(~hit(z),missing) and not ((~hit(z)==np.roll(missing,8,2)).all((1,2))).any()
for zz in z:
 assert ndi.label(~hit(zz))[1]==1
geo=Geod(ellps='WGS84')
D=json.load(open('../../markleverage/src/witnesses.geojson'))
feat,=[f for f in D['features'] if f['properties']['name']=='strip_flip']
shape=sh.geometry.shape(feat['geometry'])
assert abs(abs(geo.geometry_area_perimeter(shape)[0])/1e6-879.337018)<1e-5
north=np.gradient(g.la);east=np.gradient(g.lo)*np.cos(np.deg2rad(g.la))
norm=np.hypot(north,east)
def ll(s,d):
 y=np.interp(s,g.dist,g.la)
 Y=y-d*np.interp(s,g.dist,east/norm)/60
 X=np.interp(s,g.dist,g.lo)+d*np.interp(s,g.dist,north/norm)/60/np.cos(np.deg2rad((y+Y)/2))
 return np.stack([X,Y],-1)
st=(slice(211,219),slice(39,47))
i,j=np.mgrid[211:219,39:47]
ss,dd=g.s[i],g.d[j]
t=np.arange(10)*.2+.1
s,d=np.meshgrid(t,t)
X,Y=np.moveaxis(ll(ss[...,None]+s.ravel(),dd[...,None]+d.ravel()),-1,0)
assert sh.contains_xy(shape,X,Y).all()
with chdir('../../seabed'):obs=[hit(Raster(k,3).sample(X,Y))for k in range(4)]
vis=np.load('../../markalltiles/src/terrain.npy',mmap_mode='r')[1][st]
assert np.array_equal(np.any(obs,axis=0),vis)
print('Controls 4096 gaps, 4096 intact and 4096 shifted. Overview samples match',vis.size,'per product',*[int(o.sum())for o in obs])
corners=(np.stack([g.x,g.y],-1)[210:220,38:48])
corners=sum(corners[a:a+9,b:b+9]for a,b in np.ndindex(2,2))/4
def clipping(r,polygon):
 w=geometry_window(r,[polygon])
 m=geometry_mask([polygon],(int(w.height),int(w.width)),r.window_transform(w),invert=True)
 return w,m
def points(r,u,v):
 a,b=~r.transform*(u,v)
 return np.floor(a).astype(int),np.floor(b).astype(int)
parts=[];rows=[]
for key,path in [('gp','../../surveygap/raw/gp.tif'),('dhj','../../turncomplete/raw/dhj_full.tif')]:
 with rio.open(path) as r:
  assert r.crs.to_epsg()==4326
  w,m=clipping(r,shape)
  img=r.read(1,window=w)
  x,y=points(r,X,Y)
  nativ=hit(img[y-int(w.row_off),x-int(w.col_off)])
  parts.append(nativ)
  vals=np.array([x[0]for x in r.sample(zip(X.ravel()[:4096],Y.ravel()[:4096]))])
  assert np.array_equal(hit(vals),nativ.ravel()[:4096])
  gap=m&~hit(img)
  print(key,'shape',m.shape,'total',m.sum(),'missing',gap.sum(),'missing samples',(~nativ).sum(),'values',img[m].min(),img[m].max(),flush=True)
  if key=='gp':
   edge=m&~ndi.binary_erosion(m)
   a,n=ndi.label(gap,structure=np.ones((3,3),int))
   counts=np.bincount(a.ravel())[1:]
   print('8 connected missing regions',n,'touching edge',np.sum(np.unique(a[edge])>0))
   if n:
    boxes=ndi.find_objects(a)
    local=[]
    for idx in np.argsort(-counts):
     if counts[idx]<4:break
     box=boxes[idx];cur=a[box]==idx+1
     edt=ndi.distance_transform_edt(np.pad(cur,1))[1:-1,1:-1]
     v,u=np.unravel_index(edt.argmax(),cur.shape)
     lon,lat=r.window_transform(w)*(u+box[1].start+.5,v+box[0].start+.5)
     local.append([idx+1,counts[idx],int((edge[box]&cur).any()),edt.max(),lat,lon])
    write('gaps','id missing_pixels touches_edge max_edt_px lat lon',local)
    print('largest',local[:1],'widest',max(local,key=lambda row:row[3],default=None))
   del a,edge
  del m,img,gap
  for a,b in np.ndindex(8,8):
   outline=ll(ss[a,b]+np.array([0,2,2,0]),dd[a,b]+np.array([0,0,2,2]))
   alt=corners[[a,a+1,a+1,a],[b,b,b+1,b+1]]
   record=[key,a+211,b+39,int(nativ[a,b].sum())]
   for corners4 in [outline,alt]:
    poly=sh.Polygon(corners4);w,m=clipping(r,poly)
    good=m&hit(r.read(1,window=w))
    lat=r.window_transform(w).f-r.res[1]*(np.arange(len(m))+.5)
    phi=np.deg2rad(lat)
    wt=np.cos(phi)/(1-.00669438*np.sin(phi)**2)**2
    record.extend([m.sum(),good.sum(),good.sum(1)@wt/(m.sum(1)@wt)])
   rows.append(record)
  x=np.array(rows[-64:])[:,4:].astype(float)
  print(key,'cells',x[:,0].sum(),x[:,1].sum(),'mean visible',x[:,2].mean(),'min',x[:,2].min(),'geometry max diff',abs(x[:,2]-x[:,5]).max())
write('cells','source i j count100 pixels visible frac pixels_alt visible_alt frac_alt',rows)
np.save('observed.npy',np.stack(parts+obs))
