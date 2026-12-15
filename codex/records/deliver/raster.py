from tags import *
import zlib
class Raster:
 def __init__(self,i,level):
  self.data=Path(f'{i}.tif').read_bytes()
  self.i=i
  pp=list(pages(i))
  self.p=pp[level]
  self.w,self.h=int(self.p[256][0]),int(self.p[257][0])
  self.left,self.top=pp[0][33922][3:5]
  self.dx=pp[0][33550][0]*pp[0][256][0]/self.w
  self.dy=pp[0][33550][1]*pp[0][257][0]/self.h
  self.cols=(self.w+511)//512
  self.dtype=np.dtype('<u2' if self.p[258][0]==16 else 'u1')
  assert self.p[259][0]==8 and self.p[317][0]==1 and self.p[322][0]==self.p[323][0]==512
 def block(self,b):
  a,n=int(self.p[324][b]),int(self.p[325][b])
  d=zlib.decompress(self.data[a:a+n])
  return np.frombuffer(d,dtype=self.dtype).reshape((512,512))
 def xy(self,x,y):
  return np.floor((x-self.left)/self.dx).astype(int),np.floor((self.top-y)/self.dy).astype(int)
 def sample(self,x,y):
  j,k=self.xy(x,y)
  b=(k//512)*self.cols+(j//512)
  valid=(j>=0)&(j<self.w)&(k>=0)&(k<self.h)
  z=np.full(x.shape,-1,dtype='int32')
  for bid in np.unique(b[valid]):
   m=(b==bid)&valid
   z[m]=self.block(int(bid))[k[m]%512,j[m]%512]
  return z
if __name__=='__main__':
 for i in range(4):
  r=Raster(i,3);a=Raster(i,0)
  hist=np.zeros(65536,dtype=np.int64)
  for j in range(len(r.p[324])):hist+=np.bincount(r.block(j).flatten(),minlength=65536)
  k=hist.argsort()[::-1][:12];print(i,list(zip(k.tolist(),hist[k].tolist())),np.nonzero(hist)[0][-12:])
  X,Y=np.meshgrid(np.arange(91.05,92.99,.001),np.arange(-36.15,-35.37,.001))
  z=r.sample(X,Y)
  print('region',np.unique(z,return_counts=True)[0][:10],[(int(j),np.sum(z==j).item()) for j in k[:5]])
  for x,y in [(91.25,-35.68),(92.34,-35.94),(92.78,-35.61)]:
   j,l=a.xy(x,y)
   print(x,r.sample(np.array([x]),np.array([y])),a.p[325][(l//512)*a.cols+j//512] if j>=0 and l<a.h else None)
