from helpers import *
import sys,hashlib
from rasterio.warp import reproject,Resampling
def record(path):
 with open(path,'rb')as f,open('geometry.sha256','a')as out:
  print(hashlib.file_digest(f,'sha256').hexdigest(),path.name,sep='  ',file=out)
 return path
def tile(k,src,sonar,arc,trace,vector):
 name=f'S{k}_{k+1}'
 with rasterio.open(record(src/f'bathy_{name}.tif')) as d:
  h,w=d.shape;t=d.transform;depth=d.read(1).astype(float)
  assert d.crs.to_epsg()==4326
 x=t.c+(np.arange(w)+.5)*t.a
 y=t.f+(np.arange(h)+.5)*t.e
 X,Y=np.meshgrid(x,y)
 dist=signed_cross_arc_nm(arc,Y,X)
 keep=(Y>=-k-1)&(Y<-k)&(dist>=-40)&(dist<40)
 ix=16*np.floor((-25-Y[keep])*4)+np.floor((dist[keep]+40)/5)
 area=abs(t.a*t.e)*(EARTH_RADIUS_KM*math.pi/180)**2*np.cos(np.radians(Y[keep]))
 slope,rel,_=compute_slope_and_relief(depth,y,abs(t.a),abs(t.e))
 tow=compute_effective_pod(slope,rel,'atsb_towfish')
 auv=compute_effective_pod(slope,rel,'hugin_auv')
 v=rasterize_geom_list(vector,(h,w),t);o=rasterize_geom_list(trace,(h,w),t)
 alpha=np.zeros((h,w),np.uint8);extent=np.zeros_like(alpha)
 if 32<=k<=38:
  with rasterio.open(record(sonar/f'mosaic5m_z10_{name}.tif'))as d:
   for source,dst in [(rasterio.band(d,1),alpha),(np.ones(d.shape,np.uint8),extent)]:
    reproject(source=source,destination=dst,src_transform=d.transform,src_crs=d.crs,dst_transform=t,dst_crs='EPSG:4326',resampling=Resampling.nearest)
 assert (alpha<=extent).all()
 print(k,keep.sum(),np.sum(~np.isfinite(depth[keep])),int((alpha[keep]>0).sum()))
 np.savez('grid%d.npz'%k,keep=keep,ix=ix.astype(int),area=area,tow=tow[keep],auv=auv[keep],v=v[keep],o=o[keep],alpha=alpha[keep].astype(bool),extent=extent[keep].astype(bool),slope=slope[keep],x=x,y=y)
if __name__=='__main__':
 src,sonar,kml,oi=map(Path,sys.argv[1:])
 Path('geometry.sha256').write_text('')
 arc=SeventhArc(record(kml))
 trace=load_geom_list(record(oi/'oi-2018-coverage-traced.geojson'),lambda f:f['properties'].get('kind')=='covered')
 vector=load_geom_list(record(sonar/'phase2_sss_deeptow.geojson'))
 for k in range(25,40):tile(k,src,sonar,arc,trace,vector)
