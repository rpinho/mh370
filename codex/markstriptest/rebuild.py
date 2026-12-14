from foot import *
import sys,rasterio as rio
sys.path.insert(0,str(base/'mh370_100m_mc_master_grid/src'))
from mh370_100m import arc_grid as u
grid=dict(np.load('../../markgrid/src/raw/master_grid_2x2nm.npz'))
arc=u.CurvilinearSeventhArc(doc)
fixes,counts=u.load_armada_on_station_fixes(src/'armada')
tree=u.build_armada_kdtree(fixes)
shp=grid['lat_grid'].shape
print(shp,counts,flush=True)
n=np.prod(shp)
lat,lon=arc.sd_to_latlon(*np.meshgrid(u.S_CENTERS,u.D_CENTERS,indexing='ij'))
assert np.max(abs(lat-grid['lat_grid']))<3e-6 and np.max(abs(lon-grid['lon_grid']))<6e-6
polys={str(k):progress.buffer(k*1000)for k in [-3,3,10,20]}
for t in [strip,box,early,*polys.values()]:s.prepare(t)
def compute(y,x,mos,slope,flat=False):
 a=s.contains_xy(box,x,y)
 b=s.contains_xy(early,x,y)
 c=s.contains_xy(strip,x,y)
 X,Y=T.transform(x,y)
 qb={key:s.contains_xy(mask,X,Y) for key,mask in polys.items()}
 near=u.query_armada_cleared(y,x,tree)
 A=mos*(.9 if flat else u.terrain_pod(slope,.9,15.,3.5))
 C=near*(.9 if flat else u.terrain_pod(slope,.9,18.,4.))
 B=.85 if flat else u.terrain_pod(slope,.85,18.,4.)
 masks={'fill':a,'cut':a&~b,'strip':c,'intersect':a&c,'union':a|c,'nomos':a&~mos,'outside':a&(~b|c),'off':np.zeros_like(c),'add':c|(a&~b)}
 for key,t in qb.items():masks['trace'+key]=t
 result={'mosaic_frac':mos,'oi18_frac':a,'oi2526_frac':near,'pod_atsb':A,'pod_oi18':a*B,'pod_oi2526':C,'pod_atsb_oi18':1-(1-A)*(1-a*B)}
 for key,t in masks.items():
  P=t*B
  result[key]=1-(1-A)*(1-P)*(1-C)
  if key in ('fill','cut','strip','off','outside'):
   result[key+'_norecent']=1-(1-A)*(1-P)
   result[key+'_corr']=np.maximum(np.maximum(A,P),C)
   result[key+'_corrAB']=1-(1-np.maximum(A,P))*(1-C)
  if key in ('fill','strip','outside'):
   result[key+'_extra']=(1-A)*P*(1-C)
 return result
def main():
 cnt=np.zeros(n)
 # Same no-data fallback as source. Center cells use flat probabilities.
 grid0=compute(lat.ravel(),lon.ravel(),np.zeros(n,bool),np.zeros(n),flat=True)
 sums={k:np.zeros(n)for k in grid0}
 for band,_,_ in u.BANDS:
  with rio.open(src/f'sonar/bathy_{band}.tif')as b:
   z=b.read(1).astype(np.float32);tr=b.transform
  with rio.open(src/f'sonar/mosaic5m_z10_{band}.tif')as m:
   pix=m.read(1);assert tr==m.transform and z.shape==pix.shape
  a=np.arange(z.shape[0]);b=np.arange(z.shape[1])
  lat1=tr.f+tr.e*(a+.5);lon1=tr.c+tr.a*(b+.5)
  z=np.where(np.isfinite(z)&(z<0)&(z>-10000),z,np.nan)
  dy,dx=np.gradient(z,abs(tr.e)*110940.,1.)
  dx=dx/(abs(tr.a)*111320*np.cos(np.deg2rad(lat1))[:,None])
  slope=np.nan_to_num(np.clip(np.degrees(np.arctan(np.hypot(dx,dy))),0,75),nan=0).astype(np.float32)
  x,y=np.meshgrid(lon1,lat1)
  ss,dd=arc.latlon_to_sd(y.ravel(),x.ravel())
  i,j=np.floor((ss+360)/2).astype(int),np.floor((dd+80)/2).astype(int)
  ok=(i>=0)&(j>=0)&(i<shp[0])&(j<shp[1])&np.isfinite(z.ravel())
  ids=(i*shp[1]+j)[ok]
  mos=((pix>0)&(pix<255)).ravel()[ok]
  fields=compute(y.ravel()[ok],x.ravel()[ok],mos,slope.ravel()[ok])
  cnt+=np.bincount(ids,minlength=n)
  for k,val in fields.items():sums[k]+=np.bincount(ids,weights=val,minlength=n)
  print(band,len(ids),mos.mean(),flush=True)
 assert np.array_equal(cnt.reshape(shp)>0,grid['has_bathy'])
 out={k:np.where(cnt>0,q/np.maximum(1,cnt),grid0[k]).reshape(shp)for k,q in sums.items()}
 for k in ['mosaic_frac','oi18_frac','oi2526_frac','pod_atsb','pod_oi18','pod_oi2526','pod_atsb_oi18','fill']:
  d=abs(out[k]-grid['pod_total_ind' if k=='fill' else k])
  print(k,d.max(),(d>1e-5).sum(),flush=True)
  assert d.max()<1e-6 and d[~grid['has_bathy']].max()<1e-6
 for k in ['fill','strip','outside']:assert abs(out[k]-out['off']-out[k+'_extra']).max()<1e-6
 np.savez('layers.npz',**out,cnt=cnt.reshape(shp))
if __name__=='__main__':main()
