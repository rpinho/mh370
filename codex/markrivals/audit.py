from pathlib import Path
import json,csv,sys,os
import numpy as np
import shapely as s, rasterio as rio
from PIL import Image
from pyproj import Geod,Transformer
from datetime import datetime
M=Path('../../marknewcoverage/src')
N=Path('../../marknav/src')
g=np.load('../../markgrid/src/raw/master_grid_2x2nm.npz')
G=Geod(ellps='WGS84')
switch=list(csv.DictReader(open('../../markflowpath/src/switch.csv')))
sites=list(dict.fromkeys((float(r[k+'lat']),float(r[k+'lon'])) for r in switch for k in ['', 'rival_']))
assert len(sites)==3
p=s.union_all([s.geometry.shape(f['geometry'])for f in json.load(open(M/'oi-2018-coverage-traced.geojson'))['features'] if f['properties']['kind']=='covered'])
assert p.is_valid
labels=('AUV','DeepTow','DHJ','GoPhoenix')
sys.path.insert(0,str(Path('../../seabed').resolve()))
from raster import Raster
wd=Path.cwd()
os.chdir('../../seabed')
rasters=[Raster(i,3)for i in range(4)]
os.chdir(wd)
gp=rio.open('../../surveygap/raw/gp.tif')
assert gp.crs.to_epsg()==4326 and gp.shape==(57020,57922)
im=np.array(Image.open(N/'hes69.jpeg'),float)
assert im.shape==(742,1129,3)
mats=json.load(open(N/'registered.json'))
utm=Transformer.from_crs(4326,32746,always_xy=True)
def rows(file,data):
 with open(file,'w')as f:
  w=csv.DictWriter(f,fieldnames=data[0],lineterminator='\n')
  w.writeheader()
  w.writerows(data)
def track(f):
 st=f.read_text()
 rec=list(json.JSONDecoder().raw_decode(st[st.index('{'):])[0]['data'].values())[0]
 y,x=np.array([r[1:3]for r in rec],float).T
 epoch=[r[0] for r in rec]
 t=np.array([datetime.strptime(t,'%Y-%m-%d %H:%MZ')for t in epoch],dtype='datetime64[m]')
 return x,y,epoch,t
series={f.stem:track(f) for f in sorted(M.glob('*.js'))}
def distances(x,y,lon,lat):
 return G.inv(np.full(x.shape,lon),np.full(y.shape,lat),x,y)[2]/1000
rng=np.random.default_rng(30401)
x,y=gp.xy(rng.integers(5000,35000,4096),rng.integers(4000,42000,4096))
ix,iy=gp.index(x[0],y[0])
rr,cc=rio.transform.rowcol(gp.transform,x,y)
x2,y2=gp.xy(rr,cc)
assert np.max(np.abs(x-x2))<1e-10 and np.max(np.abs(y-y2))<1e-10
assert np.min(np.hypot(x-np.roll(x,1),y-np.roll(y,1)))>1e-6
print('4096 pixel round trips and shifted-coordinate controls')
summ=[];tracks=[];models=[];pixels=[]
for name,(lat,lon)in zip(['lead','all_rival','historical_rival'],sites):
 a,b=np.argwhere((g['lat_grid']==lat)&(g['lon_grid']==lon))[0]
 assert (a%5,b%5)==(2,2)
 tile=np.s_[a-2:a+3,b-2:b+3]
 X,Y=[g[k][tile].astype(float).ravel()for k in ('lon_grid','lat_grid')]
 assert X[12]==lon and Y[12]==lat
 tr=Transformer.from_crs(4326,f'+proj=aeqd +lon_0={lon} +lat_0={lat} +ellps=WGS84 +units=m',always_xy=True)
 q=s.transform(s.segmentize(p,.001),tr.transform,interleaved=False)
 o=s.Point(0,0)
 cover=s.contains_xy(p,X,Y)
 assert not any(cover)
 assert not q.covers(o)
 d=q.distance(o)/1e3
 assert d>max(distances(X,Y,lon,lat))
 radius=18520
 disk=o.buffer(radius,quad_segs=512)
 sample=dict(site=name,lat=lat,lon=lon,i=a//5,j=b//5,trace_inside=int(cover[12]),trace_cells=cover.sum(),edge_km=d,disk_fraction=disk.intersection(q).area/disk.area,phase1_bathy_cells=sum(s.contains_xy(s.geometry.shape(json.load(open(M/'phase1_bathy_150m.geojson'))['features'][0]['geometry']),X,Y)))
 e,n=utm.transform(X,Y)
 for label,ma in mats.items():
  col,rw=np.rint(np.c_[e/1e3,n/1e3,np.ones(25)]@ma).astype(int).T
  colors=im[rw,col]
  gray=(np.ptp(colors,axis=1)<33)&(colors.mean(1)>=65)&(colors.mean(1)<=140)
  green=np.linalg.norm(colors-[20,149,108],axis=1)<40
  pixels.append(dict(site=name,fit=label,gray_center=gray[12],green_center=green[12],gray_cells=gray.sum(),green_cells=green.sum()))
 for key in ['mosaic_frac','oi18_frac','oi2526_frac','has_bathy','pod_atsb','pod_oi18','pod_oi2526','pod_total_ind']:
  v=g[key][tile].astype(float)
  models.append(dict(site=name,field=key,center=v[2,2],minimum=v.min(),maximum=v.max(),mean=v.mean()))
 for layer,r in zip(labels,rasters):
  z=r.sample(X,Y)
  sample[layer+'_overview_center']=z[12]
  sample[layer+'_overview_cells']=np.sum((z>0)&(z!=256))
 row,col=gp.index(lon,lat)
 if 0<row<gp.height and 0<col<gp.width:
  z=np.array(list(gp.sample(zip(X,Y))))[:,0]
  z2=gp.read(1,window=rio.windows.Window(col-50,row-50,101,101))
  assert z[12]==z2[50,50] and z[12]>0 and z[12]!=256
  sample.update(gp_native_center=z[12],gp_native_cells=np.sum((z>0)&(z!=256)),gp_101x101_nonblank=((z2>0)&(z2!=256)).mean())
 else:
  sample.update(gp_native_center=-1,gp_native_cells=0,gp_101x101_nonblank=None)
  assert all((r.sample(X,Y)==-1).all()for r in rasters)
 print(sample)
 summ.append(sample)
 for k,(x,y,ep,t)in series.items():
  ds=distances(x,y,lon,lat)
  xx,yy=tr.transform(x,y)
  assert np.max(abs(ds-np.hypot(xx,yy)/1000))<1e-5
  dt=np.diff(t).astype(float)
  ok=(dt>0)&(dt<=60)
  u,v=np.diff(xx),np.diff(yy)
  frac=np.clip(-(xx[:-1]*u+yy[:-1]*v)/np.maximum(u*u+v*v,1e-10),0,1)
  chord=np.where(ok,np.hypot(xx[:-1]+u*frac,yy[:-1]+v*frac)/1000,np.inf)
  h=ds.argmin()
  l=chord.argmin()
  tracks.append(dict(site=name,file=k,count=len(ds),within_10NM=(ds<=18.52).sum(),nearest_km=ds[h],utc=ep[h],chord_km=chord[l],chord_start=ep[l],chord_min=dt[l]))
rows('summary.csv',summ);rows('tracks.csv',tracks);rows('model.csv',models);rows('operator.csv',pixels)
