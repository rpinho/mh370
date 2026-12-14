from controls import controls,stitch
import numpy as np,csv,zlib,struct,collections
from pyproj import Geod
from pathlib import Path
r=list(csv.DictReader(open('mapped.csv')))
ll=np.array([[float(a['lon']),float(a['lat'])]for a in r])
ids=[i for i,q in enumerate(r) if q['display']=='1']
assert len(ids)==370
import sys,hashlib
assert hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest()=='09ce16cf4a2543496a9a301edf3dcce01473ebd1ec5fa1884d81ccf65890d7ee'
t=np.load(sys.argv[1])
ref=t['ref'];im={}
for k in range(3):
 im[k]={}
 for key in t.files:
  if key.startswith('t'+str(k)+'_'):
   b=t[key].tobytes()
   assert len(b)-8==struct.unpack('<I',b[:4])[0] and b[-8:-4]==b[-4:]
   im[k][int(key.split('_')[1])]=np.frombuffer(zlib.decompress(b[4:-4]),'<u2'if k==2 else 'u1').reshape(512,512)
 print('decoded',k,len(im[k]))
def center(k,j):
 L,T,dx,dy,w,h=ref[k]
 lon,lat=ll[j]
 x,y=np.floor([(lon-L)/dx,(T-lat)/dy]).astype(int)
 if not (0<=x<w and 0<=y<h):return None
 assert x==int(round((lon-(L+.5*dx))/dx)) and y==int(round(((T-.5*dy)-lat)/dy))
 return x,y
def read(k,x,y):
 n=int((ref[k,4]+511)//512)
 return int(im[k][(y//512)*n+x//512][y%512,x%512])

out={'ref':ref,'ids':ids}
for k in range(3):
 small=np.full((len(ids),3,3),-1,dtype='i2')
 for i,j in enumerate(ids):
  p=center(k,j)
  if p is None:continue
  x,y=p
  small[i]=[[read(k,x+u,y+v)for u in (-1,0,1)]for v in (-1,0,1)]
  if j==327:
   z=stitch(x,y,int((ref[k,4]+511)//512),im[k],pad=270)
   assert np.array_equal(z[269:272,269:272],small[i])
   out['edge'+str(k)]=z
 out['small'+str(k)]=small
np.savez_compressed('windows.npz',**out)
