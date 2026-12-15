"""Independent field mosaics onto common WGS84 lattices with ellipsoidal area and radial cuts."""
import numpy as np,pyproj,shapely as sh,csv,json,os
from pathlib import Path
from collections import Counter
from functools import lru_cache
from figure import save
geo=pyproj.Geod(ellps='WGS84')
cx,cy=95.3,-33.177
names=['auv','dt','dhj','gp']
headers=json.load(open('data/headers.json'))
def features():
 return {name:sh.geometry.shape(g) for name,g in json.load(open('data/maps.json')).items()}
def tiles(i,overview=False):
 h=headers[str(i)];w=h['ow' if overview else 'w'];t=h['oh' if overview else 'h'];cols=h['ocols' if overview else 'cols']
 dx=h['dx']*h['w']/w;dy=h['dy']*h['h']/t
 with np.load('data/'+('view' if overview else 'mask')+str(i)+'.npz') as f:
  for key in f.files:
   b=int(key);a=f[key]
   valid=(a>0)&(a<256) if overview else np.unpackbits(a).reshape(512,512)
   if not valid.any():continue
   j=b%cols*512;k=b//cols*512
   valid=valid[:min(512,t-k),:min(512,w-j)]
   yield h['x']+j*dx,h['y']-k*dy,dx,dy,valid
def field(X,Y,overview=False):
 a=np.zeros((len(Y),len(X)),np.uint8)
 sx=X[1]-X[0];sy=Y[0]-Y[1]
 for i in range(4):
  for left,top,dx,dy,V in tiles(i,overview):
   rows,cols=V.shape
   x0,x1=np.searchsorted(X,[left,left+cols*dx])
   y0,y1=np.searchsorted(-Y,[-top,rows*dy-top])
   if x1<=x0 or y1<=y0:continue
   ix=np.floor((X[x0:x1]-left)/dx).astype(int)
   iy=np.floor((top-Y[y0:y1])/dy).astype(int)
   ix=np.clip(ix,0,cols-1);iy=np.clip(iy,0,rows-1)
   a[y0:y1,x0:x1]|=V[np.ix_(iy,ix)].astype(np.uint8)<<i
 return a
def span(y,nm):
 angles=np.linspace(0,180,8193)
 x,r,_=geo.fwd(np.full_like(angles,cx),np.full_like(angles,cy),angles,np.full_like(angles,nm*1852.))
 return np.interp(y,r[::-1],x[::-1]-cx,left=0,right=0)
def area(y,dx,dy):
 # Surface element on WGS84, km2
 e=1-(1-1/298.257223563)**2
 phi=np.deg2rad(y)
 return np.deg2rad(dx)*np.deg2rad(dy)*6378.137**2*(1-e)*np.cos(phi)/(1-e*np.sin(phi)**2)**2
def grid(step,shift=0.):
 # Degree steps chosen near 5 m at 33S. Offset gives a separate sampling phase.
 dy=step/110900;dx=step/93300
 x=cx+(np.arange(-int(75000/step),int(75000/step))+.5+shift)*dx
 y=cy-(np.arange(-int(75000/step),int(75000/step))+.5+shift)*dy
 return x,y,area(y,dx,dy)
def native_area(overview=False):
 # Unresampled per-platform pixel areas from TIFF grid.
 rows=[]
 for i,name in enumerate(names):
  out=np.zeros(4)
  for left,top,dx,dy,V in tiles(i,overview):
   y=top-(np.arange(V.shape[0])+.5)*dy;x=left+(np.arange(V.shape[1])+.5)*dx
   aa=area(y,dx,dy)
   for j,nm in enumerate([5,10,20,40]):
    h=span(y,nm)
    out[j]+=aa@np.count_nonzero((abs(x[None,:]-cx)<h[:,None])&V,axis=1)
  rows.append(dict(layer=name,product='overview' if overview else 'native',**{str(r):round(q,4) for r,q in zip([5,10,20,40],out)}))
 return rows
def measure(step,overview=False,shift=0.,hold=False):
 X,Y,aa=grid(step,shift)
 counters={n:np.zeros(16) for n in [5,10,20,40]}
 widths={n:span(Y,n) for n in counters}
 image=np.zeros((len(Y),len(X)),np.uint8) if hold else None
 # Work in strips to avoid storing the entire 5 m region in RAM.
 # Pre-index valid source tiles.
 src=[list(tiles(i,overview)) for i in range(4)]
 for y0 in range(0,len(Y),384):
  y=Y[y0:y0+384];a=np.zeros((len(y),len(X)),np.uint8)
  for i,blocks in enumerate(src):
   for left,top,dx,dy,V in blocks:
    if top<y[-1] or top-dy*V.shape[0]>=y[0]:continue
    x0,x1=np.searchsorted(X,[left,left+dx*V.shape[1]])
    p,q=np.searchsorted(-y,[-top,V.shape[0]*dy-top])
    if x1<=x0 or q<=p:continue
    ix=np.floor((X[x0:x1]-left)/dx).astype(int)
    iy=np.floor((top-y[p:q])/dy).astype(int)
    a[p:q,x0:x1]|=V[np.ix_(iy,ix)].astype(np.uint8)<<i
  for nm,width in widths.items():
   b=width[y0:y0+len(y)]
   for j,(lo,hi) in enumerate(zip(np.searchsorted(X,cx-b),np.searchsorted(X,cx+b))):
    if hi>lo:counters[nm]+=aa[y0+j]*np.bincount(a[j,lo:hi],minlength=16)
  if hold:image[y0:y0+len(y)]=a
 out=[];cats=np.arange(16)
 for n,v in counters.items():
  row=dict(step=step,phase=shift,overview=int(overview),nm=n,total=round(v.sum(),4))
  for i,name in enumerate(names):row[name]=round(v[(cats&(1<<i))!=0].sum(),4)
  row.update(gpdt=round(v[(cats&10)!=0].sum(),4),otherOnly=round(v[(cats&10)==0][1:].sum(),4),union=round(v[1:].sum(),4),percent=round(100*v[1:].sum()/v.sum(),4))
  out.append(row)
 if hold:np.savez_compressed('lattice.npz',X=X,Y=Y,aa=aa,image=image)
 return out
def run():
 rows=[]
 for step,overview,shift,hold in [(20,False,0.,True),(20,True,0.,False),(5,False,0.,False),(5,False,.5,False)]:
  rows.extend(measure(step,overview,shift,hold));print('lattice',rows[-1],flush=True)
  save('radial',rows)
 save('native',native_area()+native_area(True))
if __name__=='__main__':run()
