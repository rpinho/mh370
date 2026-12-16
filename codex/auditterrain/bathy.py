import numpy as np,sys,csv
from PIL import Image
from scipy.interpolate import RegularGridInterpolator as R
from scipy.ndimage import sobel,minimum_filter
from pyproj import Geod
from netCDF4 import Dataset
g=Geod(ellps='WGS84')
im=Image.open(sys.argv[2]);z=np.array(im,float)
tags=im.tag_v2
assert (1025,0,1,1) in [tags[34735][i:i+4]for i in range(4,len(tags[34735]),4)]
a,b=tags[33550][:2];c,d=tags[33922][3:5]
with Dataset(sys.argv[1])as m:
 assert m['z'].node_offset==0
 nx,ny=m['dimension'][:]
 lon=np.linspace(*m['x_range'][:],nx);lat=np.linspace(*m['y_range'][:],ny)
 zz=m['z'][:].filled(np.nan).reshape(ny,nx)[::-1,:].astype(float)
interp=R((lat,lon),zz,bounds_error=False)
x,y=np.meshgrid(np.arange(z.shape[1]),np.arange(z.shape[0]))
def locate(off):
 X=c+(x+off)*a;Y=d-(y+off)*b
 return Y,X,(Y>=-32.5)&(Y<=-32)&(X>=94.9)&(X<=96.5)&(z<0)&np.isfinite(z)
common=locate(0)[2]&locate(.5)[2]
print('grid metres at -32.25',g.inv(96,-32.25,96+a,-32.25)[2],g.inv(96,-32.25,96,-32.25-b)[2])
print('offset',g.inv(c,-32.25,c+a/2,-32.25-b/2)[2])
rows=[]
for shift in (0,.5):
 Y,X,mask=locate(shift)
 for label,u in [('native',mask),('common',common)]:
  diff=interp((Y[u],X[u]))-z[u];diff=diff[np.isfinite(diff)]
  rows.append(dict(offset=shift,mask=label,n=len(diff),bias=np.mean(diff),rmse=np.sqrt(np.mean(diff**2)),abs95=np.percentile(abs(diff),95)))
  print(rows[-1])
with open('alignment.csv','w')as f:
 w=csv.DictWriter(f,list(rows[0]));w.writeheader();w.writerows(rows)
assert rows[0]['n']==195563 and round(rows[0]['rmse'],2)==12.72
s=np.load('grid.npz')
x0=s['lon'];y0=s['lat'];o=s['offset'];a0=s['arc']
def slope(v,X,Y):
 dx=g.inv(96,-32.25,96+X[1]-X[0],-32.25)[2];dy=g.inv(96,-32.25,96,-32.25+Y[1]-Y[0])[2]
 sl=np.degrees(np.arctan(np.hypot(sobel(v,axis=0)/(8*dy),sobel(v,axis=1)/(8*dx))))
 sl[[0,-1],:]=np.nan;sl[:,[0,-1]]=np.nan
 return R((Y,X),sl,bounds_error=False)((y0,x0))
sa=slope(z,X[0],Y[:,0])
sm=slope(interp((Y,X)),X[0],Y[:,0])
good=np.isfinite(sa+sm+s['slope_deg'])&(o%2==0)
for l in [s['slope_deg'],sm,sa]:
 print(good.sum(),np.percentile(l[good],[50,95,100]),sum(l[good]>15),sum(l[good]>20))
for q in [((a0==-31.94)&(o==12)),((a0==-31.98)&(o==0))]:
 print('slope',s['slope_deg'][q],sm[q],sa[q])
print('miss',np.sum((sa[good]>15)!=(sm[good]>15)),np.sum((sa[good]>15)!=(s['slope_deg'][good]>15)))
with open('slopes.csv','w')as f:
 w=csv.writer(f);w.writerow(['arc','nm','lat','lon','GMRT_native','GMRT_resampled','narrow_tile'])
 w.writerows(np.c_[a0,o,y0,x0,s['slope_deg'],sm,sa][good])

# Use the same footprint for each registration. Keep the slope comparison above unchanged.
def registration(dx,dy):
 X=c+(x[common]+dx)*a
 Y=d-(y[common]+dy)*b
 delta=interp((Y,X))-z[common]
 return float(np.sqrt(np.nanmean(delta**2)))
print("common mask", common.sum())
for dx,dy in [(0,0),(.5,.5),(.5,0),(0,.5)]:
 print('x, y offsets (pixels), RMS m',dx,dy,registration(dx,dy))
assert common.sum()==194836 and round(registration(0,.5),2)==3.43
best=min((registration(i/20,j/20),i/20,j/20) for i in range(-4,7) for j in range(6,15))
print('best RMS m, x, y in tested grid',best)
assert best[1:]==(.05,.5) and round(best[0],2)==3.35
