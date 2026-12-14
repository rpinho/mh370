from tags import *
from pyproj import Transformer
import zlib,hashlib,csv
root=Path('../raw')
with open(root/'mbes.zip','rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()=='49b465666f5f9b28e19f23eaa3bbcc73bdc5da05f014de1598241c7a6437c167'
t=next(pages(root/'grid0'));d=(root/'grid0.tif').read_bytes()
assert hashlib.sha256(d).hexdigest()=='2487be579a739843055963af7ba5b4ca1b315203e0817d8e185d367ba9150da4'
assert t[259][0]==8 and t[317][0]==1 and t[339][0]==3 and t[322][0]==512 and b'Pseudo-Mercator' in bytes(t[34737])
mask=float(bytes(t[42113]).strip(b'\x00'))
assert mask==np.finfo('f4').min
L,T=t[33922][3:5];step=t[33550][0]
assert step==30
n=(int(t[256][0])+511)//512
r=list(csv.DictReader(open('survey.csv')))
ll=np.array([[float(a['lon']),float(a['lat'])] for a in r])
x,y=Transformer.from_crs(4326,3857,always_xy=True).transform(*ll.T)
I=np.floor((x-L)/step).astype(int);J=np.floor((T-y)/step).astype(int)
a,b=np.broadcast_arrays(I[:,None,None]+np.arange(-140,141)[None,None,:],J[:,None,None]+np.arange(-140,141)[None,:,None])
ids=(b//512)*n+a//512
z=np.zeros(a.shape,dtype='f4')
for k in np.unique(ids):
 start,size=int(t[324][k]),int(t[325][k])
 v=np.frombuffer(zlib.decompress(d[start:start+size]),dtype='<f4').reshape(512,512)
 idx=ids==k;z[idx]=v[b[idx]%512,a[idx]%512]
 for j in np.flatnonzero(ids[:,140,140]==k): assert v[J[j]%512,I[j]%512]==z[j,140,140]
assert np.isfinite(z).all()
print('nonblank min max and count',z[z!=mask].min(),z.max(),(z!=mask).sum(),len(np.unique(ids)))
np.savez_compressed('mbes.npz',X=L+(I+.5)*step,Y=T-(J+.5)*step,mask=mask,z=z)
