"""Read cached GA archive bytes and the previous replay ledger. No network."""
from core import *
from functools import lru_cache
import struct,zlib
from tags import pages
def recover(b):
 candidates=[]
 for j in (0,1):
  a=np.frombuffer(b[j:j+2*((len(b)-j)//2)],'<u2')
  ii=np.where(((a[:-1]^a[1:])==65535)&(a[:-1]>=8000))[0]*2+j
  candidates.extend(k-1 for k in ii if k>0 and b[k-1]==0)
 for k in sorted(candidates)[:50]:
  try:v=zlib.decompressobj(-15,zdict=bytes(32768)).decompress(b[k:],65000000)
  except zlib.error:continue
  if len(v)>1000000:return v
 raise RuntimeError('No DEFLATE block')
def blocks():
 tif=root/'north/3.tif'
 assert digest(tif.read_bytes())==h['sha256']
 d=next(pages(str(tif)[:-4]))
 assert d[258][0]==16
 ledger={int(t['tile']):t for t in read('data/tiles') if t['i']=='3'}
 blocks={}
 for r in read('data/ranges'):
  if r['i']!='3':continue
  a=int(r['start']);n=int(r['size'])
  p=next(root/name/'parts'/f'{a}-{a+n}' for name in ['review2022','fields','north'] if (root/name/'parts'/f'{a}-{a+n}').exists())
  b=p.read_bytes();assert digest(b)==r['sha256']
  v=recover(b);off=int(r['offset'])
  assert len(v)==int(r['expanded'])
  for k,info in ledger.items():
   j=int(d[324][k])-off;m=int(d[325][k])
   if j<65536 or j+m+4>len(v):continue
   assert struct.unpack_from('<I',v,j-4)[0]==m and v[j+m-4:j+m]==v[j+m:j+m+4]
   raw=zlib.decompress(v[j:j+m])
   assert digest(raw)==info['sha256']
   b=np.frombuffer(raw,dtype='<u2')
   assert b.max()<=255
   blocks[k]=b.reshape(512,512).astype('uint8') if b.any() else None
 assert set(blocks)==set(ledger)
 return blocks
def sonar():
 parts=blocks();samples={}
 for km,tag in stations():
  x,y=coords(km,T[:,None],Z[None,:])
  row,col,ids=rc(x,y)
  a=np.full(ids.shape,-1,dtype='int16')
  for k in np.unique(ids):
   if k not in parts:continue
   ok=ids==k
   a[ok]=parts[k][row[ok]%512,col[ok]%512] if parts[k] is not None else 0
  samples[str(km)]=a
 np.savez_compressed(data/'samples.npz',**samples)
def depths():
 path=root/'records/grid'
 d=path.with_suffix('.tif').read_bytes();f=next(pages(str(path)))
 assert f[259][0]==8 and f[317][0]==1 and f[339][0]==3 and f[322][0]==512 and b'Pseudo-Mercator' in bytes(f[34737])
 x0,y0=f[33922][3:5];p=f[33550][0];cols=(int(f[256][0])+511)//512
 assert p==150
 @lru_cache(maxsize=80)
 def tile(b):
  off,size=int(f[324][b]),int(f[325][b])
  return np.frombuffer(zlib.decompress(d[off:off+size]),dtype='<f4').reshape(512,512)
 cache={}
 for km,tag in stations():
  lon,lat=coords(km,np.array(0.),np.array(0.))
  a,b=web.transform(lon,lat)
  i=int((a-x0)//p)+np.arange(-80,81);j=int((y0-b)//p)+np.arange(-80,81)
  z=np.array([[tile(r//512*cols+c//512)[r%512,c%512] for c in i] for r in j])
  z[z< -1e30]=np.nan
  scale=geo.inv(lon,lat,lon+.001,lat)[2]/111.319490793
  cache['x'+str(km)]=(x0+(i+.5)*p-a)*scale
  cache['y'+str(km)]=(y0-(j+.5)*p-b)*scale
  cache['z'+str(km)]=z
 np.savez_compressed(data/'terrain.npz',**cache)
 Path('terrain_sha.txt').write_text(digest(d)+'  grid.tif\n')
if __name__=='__main__':sonar();depths()
