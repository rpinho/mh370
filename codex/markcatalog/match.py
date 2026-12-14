from pathlib import Path
import csv,json
import numpy as np
from pyproj import Geod
from scipy import ndimage as nd
import rasterio as ri
import shapely as sh
from shapely.geometry import shape
from contextlib import ExitStack
root=Path('../..')
g=Geod(ellps='WGS84')
def rows(p):return list(csv.DictReader(open(root/p)))
def points(f,x='lon',y='lat',name=lambda r,i:str(i),keep=lambda r:True):
 return [(name(r,i),float(r[x]),float(r[y])) for i,r in enumerate(rows(f),2) if keep(r) and r[x] and r[y] and float(r[x])>80]
def near(pt,records):
 ll=np.array([r[1:] for r in records])
 d=g.inv(*np.broadcast_to(pt,ll.shape).T,*ll.T)[2]
 j=d.argmin()
 return records[j],float(d[j])
def validate():
 rng=np.random.default_rng(46157)
 n=4096
 x,y=rng.uniform(93,95,n),rng.uniform(-35,-33,n)
 b=rng.uniform(0,360,n)
 for l,u in [(0,99.9),(100.1,500),(501,1000)]:
  d=rng.uniform(l,u,n)
  xx,yy,_=g.fwd(x,y,b,d)
  obs=g.inv(x,y,xx,yy)[2]
  assert np.max(abs(d-obs))<1e-6
  assert np.sum(obs<=100)==(n if l==0 else 0)
  print('injected range',l,u,'hits<=100m',int(np.sum(obs<=100)))
 perm=rng.permutation(n)
 mask=perm!=np.arange(n)
 d=g.inv(x[mask],y[mask],x[perm[mask]],y[perm[mask]])[2]
 print('scrambled',len(d),'hits at 100 and 500m',int((d<=100).sum()),int((d<=500).sum()))
 # A false match at short range can be separated by even one valid image pixel.
 for _ in range(n):
  z=np.ones((21,21),bool)
  k=rng.integers(3,18)
  z[:,k]=False
  loc=rng.integers(0,21,2)
  a,b=(loc[0],k-1),(loc[1],k+1)
  assert not same(z,a,b)
  z[rng.integers(0,21),k]=True
  assert same(z,a,b)
 print('4096 barrier and 4096 connected controls agree')
def same(z,a,b):
 lab=nd.label(z)[0]
 return lab[a]!=0 and lab[a]==lab[b]
def catalogs():
 base='simsmall/src/'
 p=points(base+'native.csv','x','y',lambda r,i:r['site']+' overview')
 p+=points(base+'native.csv','px','py',lambda r,i:r['site']+' native')
 p+=points(base+'shapes.csv','px','py',lambda r,i:r['n']+' shape')
 p+=points(base+'pairs.csv','x','y',lambda r,i:r['n']+' partner')
 p+=points(base+'components.csv','x','y',lambda r,i:'overview row '+str(i))
 return dict(sim=p,
   oldauto=points('review2022/analysis/largest.csv',name=lambda r,i:r['layer']+'-'+r['connect']+' row '+str(i)),
   marks=points('surveygap/src/centroids.csv','longitude','latitude',lambda r,i:r['index']),
   chart=points('review2022/analysis/examples.csv',name=lambda r,i:r['id']),
   contacts=points('contacts/deliver/catalog.csv',name=lambda r,i:'row '+str(i)),
   previous=points('review2022/analysis/data/points.csv',name=lambda r,i:r['group']+' row '+str(i)),
   local=points('markrepeat/src/union_full_common.csv',name=lambda r,i:r['id'],keep=lambda r:r['touches_edge']=='0'),
   simmap=points('simmap/src/points.csv','x','y'),
   coveragechecks=points('coverage_priority/local/sites.csv'),south=points('south_maps/holes.csv','label_x','label_y'))
def native(ds,pt):
 # Sample all four native layers at centers of the first layer's pixels.
 q=ds[0]
 k,j=q.index(*pt)
 half=1800 if abs(pt[0]-94.84382652615)<.00001 else 660
 x=q.transform.c+q.transform.a*(np.arange(j-half,j+half+1)+.5)
 y=q.transform.f+q.transform.e*(np.arange(k-half,k+half+1)+.5)
 blank=np.ones((len(y),len(x)),bool)
 for layer in ds:
  a=layer.transform
  jj=np.floor((x-a.c)/a.a).astype(int)
  kk=np.floor((y-a.f)/a.e).astype(int)
  inside=(jj>=0)&(jj<layer.width)
  valid=(kk>=0)&(kk<layer.height)
  if not np.any(inside) or not np.any(valid):continue
  l,r=jj[inside].min(),jj[inside].max()+1
  u,d=kk[valid].min(),kk[valid].max()+1
  z=layer.read(1,window=((u,d),(l,r)))[np.ix_(kk[valid]-u,jj[inside]-l)]
  blank[np.ix_(valid,inside)] &= (z==0)|(z==256)
 assert blank[half,half]
 label=nd.label(blank)[0]
 component=label==label[half,half]
 edge=component[0].any() or component[-1].any() or component[:,0].any() or component[:,-1].any()
 dy=g.inv(pt[0],pt[1],pt[0],pt[1]+q.transform.e)[2]
 dx=g.inv(pt[0],pt[1],pt[0]+q.transform.a,pt[1])[2]
 def inside(r):
  v,w=q.index(*r[1:])
  v,w=v+half-k,w+half-j
  return bool(0<=v<len(y) and 0<=w<len(x) and component[v,w])
 assert not edge
 iy,ix=np.where(component)
 return inside,float(component.sum()*dx*dy/1e6),bool(edge),x[ix],y[iy]
def rowsout(path,data):
 with open(path,'w') as f:
  w=csv.DictWriter(f,fieldnames=data[0].keys(),lineterminator='\n')
  w.writeheader();w.writerows(data)
def main():
 validate()
 targets=points('markfullscan/src/primary_refined.csv','test_lon','test_lat',lambda r,i:r['component'],lambda r:r['has_disk']=='yes')
 assert len(targets)==15
 c=catalogs()
 print('entries (includes repeats)',{k:len(v) for k,v in c.items()})
 result=[];audit=[]
 def layer(path,key,val):
  return [shape(r['geometry']) for r in json.load(open(root/path))['features'] if r['properties'][key]==val][0]
 gap=layer('simsmall/src/areas.geojson','group','atsbgap')
 early=layer('mh370/oi2018_gaps.geojson','layer','gap2018')
 sh.prepare(gap);sh.prepare(early)
 raster=['surveygap/raw/gp.tif','turncomplete/raw/dhj_full.tif','markrepeat/raw/phase0.tif','markrepeat/raw/phase1.tif']
 vectors=['phase2_sas_gophoenix','phase2_sas_dhj','phase2_sss_deeptow']
 shapes=[shape(json.load(open(root/f'marknewcoverage/src/{f}.geojson'))['features'][0]['geometry']) for f in vectors]
 interiors=[sh.Polygon(r) for shape0 in shapes for poly in shape0.geoms for r in poly.interiors]
 print('vector interior rings',len(interiors))
 with ExitStack() as stack:
  ds=[stack.enter_context(ri.open(root/p)) for p in raster]
  for name,x,y in targets:
   pt=x,y
   inside,area,edge,xs,ys=native(ds,pt)
   rec=dict(id=name,lon=x,lat=y,approx_area_km2=round(area,4),clipped=edge)
   for k,table in c.items():
    prior,d=near(pt,table)
    rec[k+'_m']=round(d,1)
    match=inside(prior)
    audit.append(dict(id=name,source=k,label=prior[0],meters=round(d,2),same_blank=match))
    if k in ('sim','oldauto','marks','chart'):rec[k]=prior[0] if match else '-'
   rec['vector_inside']='/'.join(str(int(s.contains(sh.Point(*pt)))) for s in shapes)
   rec['explicit_vector_hole']=any(s.contains(sh.Point(*pt)) for s in interiors)
   rec['derived_gap_center']=bool(sh.contains_xy(gap,x,y))
   rec['derived_gap_pct']=round(float(sh.contains_xy(gap,xs,ys).mean()*100),3)
   rec['derived_2018_gap_center']=bool(sh.contains_xy(early,x,y))
   result.append(rec)
   print(name,rec['sim'],rec['oldauto'],rec['marks'],rec['chart'],rec['approx_area_km2'],edge)
 rowsout('matches.csv',result);rowsout('distance.csv',audit)
 for k in c:
  d=np.array([r[k+'_m'] for r in result])
  print('threshold',k,[int((d<=r).sum()) for r in [25,50,100,250,500,1000]])
 # Paired coordinates shift each target by 1–10 km, independently in each trial.
 rng=np.random.default_rng(7749)
 for k in ['sim','oldauto','marks','contacts']:
  count=np.zeros(4096,int)
  for name,x,y in targets:
   xs,ys,_=g.fwd(np.full(4096,x),np.full(4096,y),rng.uniform(-180,180,4096),rng.uniform(1000,10000,4096))
   nearby=[p for p in c[k] if g.inv(x,y,*p[1:])[2]<11000]
   hits=np.zeros(4096,bool)
   for _,xx,yy in nearby:hits|=g.inv(xs,ys,np.full(4096,xx),np.full(4096,yy))[2]<=100
   count+=hits
  print('4096 displaced sets counting 100m matches',k,'total',count.sum(),'max per set',count.max())
if __name__=='__main__':main()
