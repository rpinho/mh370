from index import *
from restart import recover
from download import fetch
import struct,collections,zlib,pyproj,csv
from scipy.ndimage import distance_transform_edt
def locate(i):
 f=fetch(i)
 raw=recover(f) if i in (1,3) else recover(recover(f))
 r=Raster(i,0)
 b=idx(r,*coords['A']) if i!=3 else idx(r,92.7146,-34.81773)
 unq=collections.Counter(map(int,r.p[325]))
 allidx=np.flatnonzero((r.p[325]>3000)&(r.p[325]<270000))
 order=allidx[np.argsort(np.abs(allidx-b))]
 offsets=collections.Counter()
 for j in order[:200]:
  n=int(r.p[325][j])
  if unq[n]>1:continue
  key=struct.pack('<I',n)+b'\x78'; a=raw.find(key)
  if a>65536 and raw.find(key,a+1)<0:offsets[int(r.p[324][j])-a-4]+=1
  if offsets and offsets.most_common(1)[0][1]>=8:break
 print('offsets',i,offsets.most_common(4),flush=True)
 off,count=offsets.most_common(1)[0]
 assert count>=8
 r.p[324]=r.p[324].astype('int64')-off;r.data=raw
 return r
def stitch(r,margin=3000):
 coords_xy=np.array([r.xy(*p) for p in coords.values()])
 pad=int(margin/4.5)+3
 x0,y0=coords_xy.min(axis=0)-pad;x1,y1=coords_xy.max(axis=0)+pad
 def tile(j,k):
  b=j+k*r.cols
  off,n=int(r.p[324][b]),int(r.p[325][b])
  assert off>65536 and off+n+4<len(r.data),(r.i,j,k,off,n)
  assert struct.unpack('<I',r.data[off-4:off])[0]==n
  assert r.data[off+n-4:off+n]==r.data[off+n:off+n+4]
  return r.block(b)
 j0,k0=max(0,x0//512),y0//512
 j1,k1=x1//512,y1//512
 z=np.vstack([np.hstack([tile(j,k) for j in range(j0,j1+1)]) for k in range(k0,k1+1)])
 x=r.left+(j0*512+np.arange(z.shape[1])+.5)*r.dx
 y=r.top-(k0*512+np.arange(z.shape[0])+.5)*r.dy
 print('mosaic',r.i,x.min(),x.max(),y.min(),y.max(),z.shape,z.min(),z.max(),flush=True)
 return z,x,y
if __name__=='__main__':
 for i in (1,0,2,3):
  r=locate(i)
  z,x,y=stitch(r,2350)
  np.savez_compressed(f'native{i}.npz',z=z,x=x,y=y)
