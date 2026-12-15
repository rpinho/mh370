"""Read native 5 m image checks, ~40 m GA overviews and original Phase 1 point samples."""
from points import *
from tags import pages
import zlib
from scipy import ndimage as nd
def meters(r,x,y):return geo.inv(x,y,x+r.dx,y)[2]/r.dx,geo.inv(x,y,x,y+r.dy)[2]/r.dy
def imagecrop(r,x,y,d):
 j,k=r.xy(x,y)
 ix=np.arange(j-d,j+d+1);iy=np.arange(k-d,k+d+1)
 n=np.full((len(iy),len(ix)),-1,dtype='i2')
 for u in np.unique(ix//512):
  for v in np.unique(iy//512):
   if not (0<=u<r.cols and 0<=v<(r.h+511)//512):continue
   z=r.block(u+v*r.cols);a,b=ix//512==u,iy//512==v
   n[np.ix_(b,a)]=z[np.ix_(iy[b]%512,ix[a]%512)]
 n[((iy<0)|(iy>=r.h)),:]=-1;n[:,((ix<0)|(ix>=r.w))]=-1
 return n
def overview():
 data={}
 for name,x,y in points():
  for i in range(4):data[name+str(i)]=imagecrop(raster(i,3),x,y,285)
 np.savez_compressed('context.npz',**data)
def bath():
 path=root/'records'/'grid'
 data=path.with_suffix('.tif').read_bytes();t=next(pages(str(path)))
 assert t[259][0]==8 and t[317][0]==1 and t[339][0]==3 and t[322][0]==512 and b'Pseudo-Mercator' in bytes(t[34737])
 x0,y0=t[33922][3:5];p=t[33550][0];n=(int(t[256][0])+511)//512
 tr=pyproj.Transformer.from_crs(4326,3857,always_xy=True)
 @lru_cache(maxsize=64)
 def tile(b):
  off,size=int(t[324][b]),int(t[325][b])
  return np.frombuffer(zlib.decompress(data[off:off+size]),dtype='<f4').reshape((512,512))
 out={}
 for name,x,y in points():
  u,v=tr.transform(x,y);i=((u-x0)//p+np.arange(-47,48)).astype(int);j=((y0-v)//p+np.arange(-47,48)).astype(int)
  z=np.array([[tile(w//512*n+e//512)[w%512,e%512] for e in i] for w in j])
  z[z< -1e30]=np.nan
  lon,lat=tr.transform(x0+(i+.5)*p,y0-(j+.5)*p,direction='INVERSE')
  sx,sy=meters(raster(1),x,y)
  out[name]=np.vstack([(lon-x)*sx,(lat-y)*sy,z])
 np.savez_compressed('terrain.npz',**out)
def offsets(r,x,y,ix,iy):
 sx,sy=meters(r,x,y)
 return (r.left+(ix+.5)*r.dx-x)*sx,(r.top-(iy+.5)*r.dy-y)*sy
def coords(r,x,y):
 j,k=r.xy(x,y)
 ix=(j//512)*512+np.arange(512);iy=(k//512)*512+np.arange(512)
 return offsets(r,x,y,ix,iy)
def analyze():
 rows=[];areas=[];terrain=[]
 with np.load('native.npz') as native,np.load('context.npz') as data,np.load('terrain.npz') as grid:
  for name,x,y in points():
   z=native[name];r=raster(1)
   j,k=r.xy(x,y);X,Y=coords(r,x,y);R=np.hypot(X,Y[:,None])
   hit=z[k%512,j%512];near=R[z>0].min()
   margin=min(-X[0],X[-1],-Y[-1],Y[0])
   row=dict(name=name,lon=x,lat=y,native=int(hit),nearestPixelM=round(near,2),centralTileSupport=round((z>0).mean(),5),nativeRadiusM=round(margin,1))
   local=z[R<=min(margin,300)]
   row['textureSD']=round(local.std(),2) if len(local) else ''
   row['minLevel']=int(local.min()) if len(local) else ''
   row['maxLevel']=int(local.max()) if len(local) else ''
   row['n']=len(local);rows.append(row)
   for i in range(4):
    r=raster(i,3);j,k=r.xy(x,y)
    X,Y=offsets(r,x,y,j+np.arange(-285,286),k+np.arange(-285,286))
    R=np.hypot(X,Y[:,None]);z=data[name+str(i)]
    valid=(z>0)&(z<256);t=dict(name=name,layer=['AUV','DT','DHJ','GoPhoenix'][i],center=int(z[285,285]))
    if valid.any():t['nearestPositiveM']=round(R[valid].min(),1)
    else:t['nearestPositiveM']=''
    t['nearestBlankM']=round(R[~valid].min(),1) if (~valid).any() else ''
    for rad in (500,1000,5000,10000):
     zone=R<=rad;t['positive'+str(rad)]=round(valid[zone].mean(),5)
    areas.append(t)
   a=grid[name];X,Y,z=a[0],a[1],a[2:];R=np.hypot(X,Y[:,None])
   slope=np.rad2deg(np.arctan(np.hypot(nd.sobel(z,0)/(8*(Y[0]-Y[1])),nd.sobel(z,1)/(8*(X[1]-X[0])))))
   q=dict(name=name,depth=round(-z[47,47],1))
   for rad in (500,1000,5000):
    m=R<=rad;h=z[m];s=slope[m]
    q['n'+str(rad)]=int(np.isfinite(h).sum());q['relief'+str(rad)]=round(np.nanmax(h)-np.nanmin(h),1)
    q['slopeMedian'+str(rad)]=round(np.nanmedian(s),2);q['slope95_'+str(rad)]=round(np.nanpercentile(s,95),2)
    q['steep'+str(rad)]=round(float(np.nanmean(s[np.isfinite(s)]>10)),4)
   terrain.append(q)
 save('center',rows);save('overview',areas);save('terrain',terrain)
if __name__=='__main__':
 if not Path('context.npz').exists():overview()
 if not Path('terrain.npz').exists():bath()
 analyze()
