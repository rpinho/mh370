from tags import *
from pyproj import Transformer
import csv,zlib,hashlib
r=[x for x in csv.DictReader(open('../../edgepair/src/cells.csv')) if int(x['i']) in (0,132) and 93<=int(x['duration'])<=98]
p=np.array([[float(x[k]) for k in ['lon','lat']] for x in r])
assert len(p)==12
x,y=Transformer.from_crs(4326,3857,always_xy=True).transform(*p.mean(0))
for n,src,h in [('depth','../../records/grid','247f4be9f1044eb1ca9305369fc117be9ab9f375632f2772c3af788c1794094e'),('back','../../turnsurvey/raw/grid0','2487be579a739843055963af7ba5b4ca1b315203e0817d8e185d367ba9150da4')]:
 t=next(pages(src));d=Path(src+'.tif').read_bytes()
 assert hashlib.sha256(d).hexdigest()==h
 assert t[259][0]==8 and t[317][0]==1 and t[339][0]==3 and t[322][0]==512 and b'Pseudo-Mercator' in bytes(t[34737])
 L,T=t[33922][3:5];step=t[33550][0]
 w=int(np.ceil((50000+(450 if n=='back'else 0))/step))+1
 a=int((x-L)//step)-w;b=int((T-y)//step)-w
 s=2*w+1
 assert min(a,b)>0 and a+s<t[256][0] and b+s<t[257][0]
 nx=(int(t[256][0])+511)//512
 arr=np.zeros((s,s),bool)
 for j in range(b//512,(b+s-1)//512+1):
  for i in range(a//512,(a+s-1)//512+1):
   k=j*nx+i;start,size=int(t[324][k]),int(t[325][k])
   v=np.frombuffer(zlib.decompress(d[start:start+size]),dtype='<f4').reshape(512,512)
   ok=np.isfinite(v)&((v>=-10000)&(v<0)if n=='depth' else (v!=np.float32(float(bytes(t[42113]).strip(b'\x00')))))
   u=i*512-a;m=j*512-b
   x0=max(0,u);y0=max(0,m);x1=min(s,u+512);y1=min(s,m+512)
   arr[y0:y1,x0:x1]=ok[y0-m:y1-m,x0-u:x1-u]
 np.savez_compressed(n+'.npz',X=L+a*step,Y=T-b*step,step=step,ok=np.packbits(arr,axis=-1),p=p)
 print(n,arr.shape,arr.sum(),p.mean(0))
 del t,d
