import sys,hashlib,zlib
from pathlib import Path
from selection import *
from pyproj import Transformer
from tags import pages
src=sys.argv[1]
d=Path(src+'.tif').read_bytes()
assert hashlib.sha256(d).hexdigest()=='247f4be9f1044eb1ca9305369fc117be9ab9f375632f2772c3af788c1794094e'
t=next(pages(src))
assert t[259][0]==8 and t[317][0]==1 and t[339][0]==3 and t[322][0]==512 and b'Pseudo-Mercator' in bytes(t[34737])
x0,y0=t[33922][3:5];p=t[33550][0];n=(int(t[256][0])+511)//512
r=list(csv.DictReader(open('mapped.csv')))
ll=np.array([[float(a['lon']),float(a['lat'])] for a in r])
x,y=Transformer.from_crs(4326,3857,always_xy=True).transform(*ll.T)
I=np.floor((x-x0)/p).astype(int);J=np.floor((y0-y)/p).astype(int)
a,b=np.broadcast_arrays(I[:,None,None]+np.arange(-3,4)[None,None,:],J[:,None,None]+np.arange(-3,4)[None,:,None])
ids=(b//512)*n+a//512
z=np.zeros(a.shape)
for k in np.unique(ids):
 start,size=int(t[324][k]),int(t[325][k])
 v=np.frombuffer(zlib.decompress(d[start:start+size]),dtype='<f4').reshape(512,512)
 idx=ids==k;z[idx]=v[b[idx]%512,a[idx]%512]
z[(z>=0)|(z< -1e4)]=np.nan
np.savez_compressed('depth.npz',X=x0+(I+.5)*p,Y=y0-(J+.5)*p,Z=z)
