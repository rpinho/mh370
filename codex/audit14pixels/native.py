import numpy as np,rasterio as rio,sys,hashlib,time
from pathlib import Path
from rasterio.windows import Window
names=['gp','dhj','auv','deeptow']
def sample(ds,t,H,W,n):
 # Full native windows, no overview. Bounds and floor follow pixel-containing-point convention.
 a=ds.transform
 assert ds.crs.to_epsg()==4326 and not any([t.b,t.d,a.b,a.d])
 ii=np.floor((t.c+t.a*(np.arange(n*W)+.5)/n-a.c)/a.a).astype(int)
 jj=np.floor((t.f+t.e*(np.arange(n*H)+.5)/n-a.f)/a.e).astype(int)
 X=np.flatnonzero((ii>=0)&(ii<ds.width))
 Y=np.flatnonzero((jj>=0)&(jj<ds.height))
 out=np.zeros((n*H,n*W),bool)
 count=[0,0,0]
 if len(X)*len(Y):
  left=ii[X[0]];width=1+ii[X[-1]]-left
  for top in np.unique(jj[Y]//512)*512:
   rows=Y[(jj[Y]>=top)&(jj[Y]<top+512)]
   b=ds.read(1,window=Window(int(left),int(top),int(width),min(512,ds.height-int(top))))
   v=b[np.ix_(jj[rows]-top,ii[X]-left)]
   out[rows[:,None],X]=(v>0)&(v!=256)
   count[0]+=v.size;count[1]+=int((v==0).sum());count[2]+=int((v==256).sum())
 return out,count
if __name__=='__main__':
 n=7
 src=Path(sys.argv[1]); paths=list(map(Path,sys.argv[2:]));assert len(paths)==4
 for path,line in zip(paths,open('imagery.sha256')):
  with path.open('rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()==line.split()[0]
 ds=[rio.open(q) for q in paths]
 print('Hashes agree')
 for k in range(32,40):
  tic=time.time()
  with rio.open(src/f'bathy_S{k}_{k+1}.tif')as d:t,H,W=d.transform,d.height,d.width
  u=np.zeros((n*H,n*W),np.uint8)
  counts=[]
  for i,r in enumerate(ds):
   b,c=sample(r,t,H,W,n)
   u|=b.astype('uint8')<<i;counts.append(c)
  np.savez_compressed('sample%d.npz'%k,flags=u,counts=counts)
  print(k,round(time.time()-tic,2),counts)
