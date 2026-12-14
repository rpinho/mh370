from inputs import *
import rasterio as rio, shapely as sh,json
from rasterio.features import geometry_window,geometry_mask,shapes
from scipy import ndimage as ndi
from pyproj import Transformer
geo=Geod(ellps='WGS84')
def read(r,X,Y):
 a,b=~r.transform*(X,Y)
 col=np.floor(a).astype(int);row=np.floor(b).astype(int)
 x0=col.min();y0=row.min()
 z=r.read(1,window=rio.windows.Window(x0,y0,col.max()-x0+1,row.max()-y0+1))
 return z[row-y0,col-x0]
def hit(x):return (x>0)&(x!=256)
gp=rio.open('../../surveygap/raw/gp.tif')
depth=rio.open('../../records/grid.tif')
tr=Transformer.from_crs(4326,depth.crs,always_xy=True)
ll=Transformer.from_crs(4326,32746,always_xy=True)
traced=sh.union_all([sh.geometry.shape(f['geometry'])for f in json.load(open('../../marknewcoverage/src/oi-2018-coverage-traced.geojson'))['features']if f['properties']['kind']=='covered'])
trace=sh.transform(traced,ll.transform,interleaved=False)
rs=[gp]+[rio.open(p)for p in ['../raw/phase0.tif','../raw/phase1.tif','../../turncomplete/raw/dhj_full.tif']]
two=[r for r in csv.DictReader(open('union_full_common.csv'))if r['touches_edge']=='0'][:2]
boxes=sh.box(93.79,-34.211,93.875,-34.134)
out=[]
def segment(base):
 w=geometry_window(base,[boxes])
 T=base.window_transform(w)
 Y,X=np.indices((int(w.height),int(w.width)))
 X,Y=T*(X+.5,Y+.5)
 scores=np.stack([read(r,X,Y) for r in rs])
 m=~hit(scores).any(0)
 assert np.array_equal(base.read(1,window=w),scores[rs.index(base)])
 print('grid',rs.index(base),'imagery missing',m.sum(),'size',m.size)
 for diag in [1,2]:
  labels,_=ndi.label(m,structure=ndi.generate_binary_structure(2,diag))
  for f in two:
   x,y=float(f['lon']),float(f['lat'])
   a,b=~T*(x,y)
   pick=labels[int(b),int(a)]
   assert pick!=0
   idx=labels==pick
   assert not idx[[0,-1],:].any() and not idx[:,[0,-1]].any()
   if base==gp and diag==2:assert idx.sum()==int(f['missing_pixels'])
   maskgeom=sh.union_all([sh.geometry.shape(geom)for geom,val in shapes(idx.astype('uint8'),mask=idx,transform=T)])
   area=sum(abs(geo.geometry_area_perimeter(sh.geometry.polygon.orient(p,1))[0])for p in sh.get_parts(maskgeom))
   px,py=ll.transform(X[idx],Y[idx])
   centered=np.stack([px-px.mean(),py-py.mean()])
   values,U=np.linalg.eigh(np.cov(centered));v=U[:,-1]
   theta=np.rad2deg(np.arctan2(*v))%180
   major,minor=np.ptp(U.T@centered,axis=1)[::-1]
   dist=ndi.distance_transform_edt(~idx,sampling=(T.e*-110930,T.a*92200))
   inside=ndi.distance_transform_edt(idx,sampling=(T.e*-110930,T.a*92200))
   center=sh.Point(*ll.transform(x,y))
   signed=trace.boundary.distance(center)*(1 if trace.contains(center)else -1)
   print(f['id'],diag,idx.sum(),'area m2, extents, axis, radius, signed trace m',np.round([area,major,minor,theta,inside.max(),signed],2))
   if base!=gp or diag!=2:continue
   out.append(dict(type='Feature',properties=dict(component=int(f['id']),area_m2=area),geometry=sh.geometry.mapping(maskgeom)))
   print('erosion 15/50/100m left',*[int((inside>r).sum())for r in [15,50,100]])
   for lab,test in [('primary',idx),('rim',(dist>0)&(dist<=25)),('ring',(dist>=250)&(dist<=1000))]:
    z=read(depth,*tr.transform(X[test],Y[test]))
    ok=(z<0)&(z>-10000)
    q=scores[0][test]
    print(lab,len(z),'GP visible',hit(q).sum(),'GP percentiles',np.percentile(q,[5,50,95]),'valid depth',ok.sum(),'depth m',np.round(np.percentile(z[ok],[5,50,95]),1))
for r in rs[:2]:segment(r)
Path('interior.geojson').write_text(json.dumps(dict(type='FeatureCollection',features=out))+'\n')
