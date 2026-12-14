import sys,hashlib,zlib
from pathlib import Path
from pyproj import Transformer
sys.path.insert(0,sys.argv[1])
from tags import pages,np
stem=sys.argv[2];buf=Path(stem+'.tif').read_bytes()
assert hashlib.sha256(buf).hexdigest()=='247f4be9f1044eb1ca9305369fc117be9ab9f375632f2772c3af788c1794094e'
g=next(pages(stem))
assert g[339][0]==3 and b'Pseudo-Mercator' in bytes(g[34737])
u,v=g[33922][3:5];s=g[33550][0];cols=(int(g[256][0])+511)//512
x,y=Transformer.from_crs(4326,3857,always_xy=True).transform(89.907,-38.018)
i=int((x-u)/s)-24;j=int((v-y)/s)-24
xx,yy=np.meshgrid(np.arange(i,i+49),np.arange(j,j+49))
d=yy//512*cols+xx//512;out=np.empty(d.shape)
for b in np.unique(d):
 p,n=[int(g[q][b])for q in (324,325)]
 a=np.frombuffer(zlib.decompress(buf[p:p+n]),dtype='<f4').reshape(512,512)
 m=d==b;out[m]=a[yy[m]%512,xx[m]%512]
print(s,out.min(),out.max())
np.savez_compressed('depth.npz',data=out,grid=[u+i*s,v-j*s,s,s,49,49])
