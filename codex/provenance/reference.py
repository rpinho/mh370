"""Align historic Phase 1 measurements to 15 arcsecond cell centres. Retain exact GA crops for replay."""
import sys,os
from pathlib import Path
from inspect_cells import *
from scipy.ndimage import map_coordinates
import pyproj,zlib,shapely as sh
sys.path.insert(0,'../records')
from tags import pages
from PIL import Image
def raw():
 path=Path('../records/grid.tif')
 data=path.read_bytes()
 a=next(pages('../records/grid'))
 scale=a[33550][0]
 x0,y0=a[33922][3:5]
 n=(int(a[256][0])+511)//512
 tr=pyproj.Transformer.from_crs(4326,3857,always_xy=True)
 xx,yy=tr.transform(X,Y)
 j=(y0-yy)/scale-.5;i=(xx-x0)/scale-.5
 yb,xb=int(j.min()//512),int(i.min()//512)
 z=np.full((int(j.max()//512)-yb+1, int(i.max()//512)-xb+1,512,512),np.nan,dtype=np.float32)
 for v,u in np.ndindex(*z.shape[:2]):
  b=(v+yb)*n+u+xb
  off,sz=int(a[324][b]),int(a[325][b])
  z[v,u]=np.frombuffer(zlib.decompress(data[off:off+sz]),dtype='<f4').reshape((512,512))
 z=z.transpose(0,2,1,3).reshape(z.shape[0]*512,z.shape[1]*512);z[z< -1.e30]=np.nan
 cj=j-512*yb;ci=i-512*xb
 near=map_coordinates(z,[cj,ci],order=0)
 interp=map_coordinates(z,[cj,ci],order=1)
 sm=np.stack([map_coordinates(z,[cj+dy,ci+dx],order=0) for dy in (-1,0,1) for dx in (-1,0,1)])
 count=np.sum(np.isfinite(sm),axis=0)
 mean=np.nansum(sm,axis=0)/np.where(count==0,np.nan,count)
 # Native SI46 rendered map: mask only. Phase 1 display figure is RGB, not elevation.
 im=Image.open('SI46_45m.tif')
 assert im.mode=='RGB' and '46S' in im.tag_v2[34737]
 x0,y0=im.tag_v2[33922][3:5];dx,dy=im.tag_v2[33550][:2]
 X46,Y46=pyproj.Transformer.from_crs(4326,32746,always_xy=True).transform(X,Y)
 J=((y0-Y46)/dy).astype(int);I=((X46-x0)/dx).astype(int)
 assert np.min(I)>=0 and np.max(I)<im.width and np.min(J)>=0 and np.max(J)<im.height
 rgb=np.asarray(im)[J,I]
 mask=np.any(rgb!=255,axis=2)
 area=json.load(open('../north/areas.geojson'))['features'][6]
 print(area['properties'])
 site=sh.geometry.shape(area['geometry'])
 sh.prepare(site)
 oi=sh.contains_xy(site,X,Y)
 np.savez_compressed('phase1.npz',near=near,interp=interp,mean=mean,count=count,mask=mask,oi=oi)
if __name__=='__main__':raw()
