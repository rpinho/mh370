from tags import *
from pyproj import Transformer
import hashlib,zlib,csv
rows=list(csv.DictReader(open('points.csv')))
lon,lat=np.array([[float(q[k])for k in ('lon','lat')]for q in rows]).T
x,y=Transformer.from_crs(4326,3857,always_xy=True).transform(lon,lat)
for name,src,h in [('depth','../../records/grid','247f4be9f1044eb1ca9305369fc117be9ab9f375632f2772c3af788c1794094e'),('back','../../turnsurvey/raw/grid0','2487be579a739843055963af7ba5b4ca1b315203e0817d8e185d367ba9150da4')]:
 t=next(pages(src));d=Path(src+'.tif').read_bytes()
 assert hashlib.sha256(d).hexdigest()==h
 assert t[259][0]==8 and t[317][0]==1 and t[339][0]==3 and t[322][0]==512 and b'Pseudo-Mercator' in bytes(t[34737])
 L,T=t[33922][3:5];step=t[33550][0]
 n=(int(t[256][0])+511)//512
 I=np.floor((x-L)/step).astype(int);J=np.floor((T-y)/step).astype(int)
 w=int(np.ceil(1400/step))+1
 a,b=np.broadcast_arrays(I[:,None,None]+np.arange(-w,w+1)[None,None,:],J[:,None,None]+np.arange(-w,w+1)[None,:,None])
 ids=(b//512)*n+a//512
 z=np.zeros(a.shape,dtype='f4')
 for k in np.unique(ids):
  start,size=int(t[324][k]),int(t[325][k])
  v=np.frombuffer(zlib.decompress(d[start:start+size]),dtype='<f4').reshape(512,512)
  idx=ids==k;z[idx]=v[b[idx]%512,a[idx]%512]
 ok=((z>=-10000)&(z<0)) if name=='depth' else (z!=float(bytes(t[42113]).strip(b'\x00')))
 print(name,step,len(rows),ok[:,w,w].sum(),ok.any((1,2)).sum(),len(np.unique(ids)))
 np.savez_compressed(name+'.npz',X=L+(I+.5)*step,Y=T-(J+.5)*step,ok=np.packbits(ok,axis=-1),step=step,w=w)
