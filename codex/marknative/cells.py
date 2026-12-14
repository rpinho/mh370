from early import *
from pyproj import Geod
from pathlib import Path
import sys,os,csv
sys.path.insert(0,str(Path('../../seabed').resolve()))
from raster import Raster
cwd=Path.cwd()
os.chdir('../../seabed')
views=[Raster(k,3)for k in range(4)]
os.chdir(cwd)
mb=r.open('../../turnsurvey/raw/grid0.tif')
G=Geod(ellps='WGS84')
def save(fname,rows):
 with open(fname,'w')as f:
  writer=csv.DictWriter(f,rows[0].keys(),lineterminator='\n')
  writer.writeheader()
  writer.writerows(rows)
def visible(z):
 return (z>0)&(z!=256)
def sample_areas(z,m,w,ds):
 # Correct for meridional scale and changing latitude across an individual cell
 t=ds.window_transform(w)
 X=t.c+t.a*(np.arange(m.shape[1])+.5)
 Y=t.f+t.e*(np.arange(m.shape[0])+.5)
 if ds.crs.to_epsg()==4326:
  phi=np.deg2rad(Y)
  cell=np.cos(phi)/(1-.00669438*np.sin(phi)**2)**2
 else:
  phi=np.arctan(np.sinh(Y/6378137))
  cell=np.cos(phi)**2/(1-.00669438*np.sin(phi)**2)**2
 return np.dot((z&m).sum(axis=1),cell)/np.dot(m.sum(axis=1),cell)
def check():
 rng=np.random.default_rng(4730)
 # Inject known visible counts into 4096 matrices, force zero/256 blanks and shuffled positions
 z=rng.integers(1,255,(4096,32),dtype=np.uint16)
 hit=rng.random(z.shape)<.4
 z[~hit]=rng.choice([0,256],size=(~hit).sum())
 assert np.array_equal(visible(z),hit)
 assert not (visible(np.roll(z,3,axis=1))==hit).all(axis=1).any()
 assert not visible(np.array([-1,0,256])).any()
 # Check grid-space polygon identity, neighboring cell disjointness and center containment
 for i,j in blocks:
  for a,b in np.ndindex(5,5):
   u,v=i*5+a,j*5+b
   p=poly(u,v)
   assert p.is_valid and p.contains(__import__('shapely').Point(grid[u,v]))
   assert p.intersection(poly(u,v+1)).area==0
check()
samples=[]
for i,j in blocks:
 hold=[]
 for a,b in np.ndindex(5,5):
  u,v=i*5+a,j*5+b
  p=poly(u,v)
  lon,lat=grid[u,v]
  h=dict(i=i,j=j,u=u,v=v,lat=lat,lon=lon,area_km2=abs(G.geometry_area_perimeter(p)[0])/1e6)
  for k in ['mosaic_frac','pod_atsb','has_bathy','mean_depth_m','max_slope_deg','oi18_frac','oi2526_frac']:
   h[k]=float(g[k][u,v])
  # Native area measured with rasterio polygon scan conversion
  z,m,w=sample(gp,p)
  h['gp_pixels']=m.sum()
  h['gp_visible_count']=(visible(z)&m).sum()
  h['gp_area']=sample_areas(visible(z),m,w,gp)
  row,col=gp.index(lon,lat)
  h['gp_center']=z[int(row-w.row_off),int(col-w.col_off)]
  assert h['gp_center']==next(gp.sample([(lon,lat)]))[0]
  # Independent integration. Sample 160x160 bilinear points per cell and re-evaluate source pixels.
  k=np.array(p.exterior.coords)[:4]
  xx,yy=np.meshgrid((np.arange(160)+.5)/160,(np.arange(160)+.5)/160)
  x,y=xx.ravel()[:,None],yy.ravel()[:,None]
  X,Y=((1-x)*(1-y)*k[0]+x*(1-y)*k[1]+x*y*k[2]+(1-x)*y*k[3]).T
  P,Q=gp.transform*(col+.5,row+.5)
  cols,rows=~gp.window_transform(w)*(X,Y)
  vz=visible(z[np.floor(rows).astype(int),np.floor(cols).astype(int)])
  h['gp_sample']=vz.mean()
  assert abs(vz.mean()-h['gp_area'])<.015
  z,m,w=sample(dh,p)
  h['dhj_area']=sample_areas(visible(z),m,w,dh)
  # 40m overviews, each evaluated on same quadrature as native GP crosscheck
  obs=[visible(t.sample(X,Y)) for t in views]
  for name,t in zip(['auv','dt','dhj','gp'],obs):
   h[name+'_40m']=t.mean()
  h['all_40m']=np.any(obs,axis=0).mean()
  h['gp_native_plus_other_40m']=(vz|np.any(obs[:3],axis=0)).mean()
  # Phase 1 terrain, native 150m Web Mercator lattice with ground-distance correction.
  z,m,w=sample(bath,p)
  h['phase1_depth_area']=sample_areas(z>-10000,m,w,bath)
  h['depth_mean']=z[(z>-10000)&m].astype(float).mean()
  z=bath.read(1,window=r.windows.Window(w.col_off-1,w.row_off-1,w.width+2,w.height+2)).astype(float)
  z[z<-10000]=np.nan
  dz=np.gradient(z)
  nl=np.hypot(*dz)[1:-1,1:-1]/(150*np.cos(np.deg2rad(lat)))
  slope=np.rad2deg(np.arctan(nl))
  good=m&np.isfinite(slope)
  h['slope_valid_area']=sample_areas(good,m,w,bath)
  h['slope_p95']=np.percentile(slope[good],95)
  h['slope_max']=np.max(slope[good])
  z,m,w=sample(mb,p)
  h['phase1_backscatter_area']=sample_areas(z>-10000,m,w,mb)
  hold.append(h)
  samples.append(h)
 def stats(name):return np.mean([v[name] for v in hold])
 print(i,j,'native gp mean',stats('gp_area'),'area weighted',np.average([v['gp_area']for v in hold],weights=[v['area_km2']for v in hold]),'vs saved',stats('mosaic_frac'),'visible native center count',sum(visible(x['gp_center']) for x in hold))
 print('other products',*[round(stats(k),6)for k in ['dhj_area','auv_40m','dt_40m','gp_40m','all_40m','gp_native_plus_other_40m','phase1_depth_area','phase1_backscatter_area']])
 print('depth mean',stats('depth_mean'),'slope p95',stats('slope_p95'),'max',max(x['slope_max']for x in hold))
 print('stored zero GP visible >0.9, >0.5',*[sum(h['mosaic_frac']==0 and h['gp_area']>t for h in hold)for t in [.9,.5]])
 print('center',hold[12],flush=True)
save('cells.csv',samples)
print('GP max crosscheck residual',max(abs(x['gp_sample']-x['gp_area'])for x in samples))
