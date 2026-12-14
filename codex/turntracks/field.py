from tags import *
import zlib,hashlib
from pyproj import Transformer
from scipy.ndimage import maximum_filter,minimum_filter
src='../../records/grid'
d=Path(src+'.tif').read_bytes()
assert hashlib.sha256(d).hexdigest()=='247f4be9f1044eb1ca9305369fc117be9ab9f375632f2772c3af788c1794094e'
t=next(pages(src))
x0,y0=t[33922][3:5];p=t[33550][0];n=(int(t[256][0])+511)//512
i0,i1,j0,j1=4096,12288,19456,26624
base=np.zeros((j1-j0,i1-i0),bool)
for j in range(j0//512,j1//512):
 for i in range(i0//512,i1//512):
  k=j*n+i
  start,size=int(t[324][k]),int(t[325][k])
  v=np.frombuffer(zlib.decompress(d[start:start+size]),dtype='<f4').reshape(512,512)
  a,b=j*512-j0,i*512-i0
  base[a:a+512,b:b+512]=(v<0)&(v>-10000)
np.savez_compressed('field.npz',origin=[x0+i0*p,y0-j0*p],step=p,mask=np.packbits(base,axis=1))
