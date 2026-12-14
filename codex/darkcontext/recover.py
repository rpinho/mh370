import os,sys,numpy as np,hashlib,struct,zlib
from pathlib import Path
here=Path.cwd()
os.chdir(sys.argv[1]);sys.path.insert(0,str(Path.cwd()))
from index import Raster
from restart import recover
r=Raster(1,0);p=here/'../powernative'
if not (p/'ranges.txt').exists():p=here/'../../powernative/src'
a=np.load(p/'native.npz');x,y=a['xy'][10]
files={int(fn.split('/')[1].split('-')[0]):(fn,d)for d,fn in [l.split()for l in (p/'ranges.txt').read_text().splitlines()]}
rows=[]
for j,start,off in [(215,3523510934,2839459418),(216,3543405762,2859433413)]:
 fn,d=files[start];buf=Path(fn).read_bytes();assert hashlib.sha256(buf).hexdigest()==d
 data=recover(buf)
 row=[]
 for i in (165,166):
  k=r.cols*j+i
  n=int(r.p[325][k]);b=int(r.p[324][k])-off
  assert struct.unpack_from('<I',data,b-4)[0]==n and data[b+n-4:b+n]==data[b+n:b+n+4]
  row.append(np.frombuffer(zlib.decompress(data[b:b+n]),dtype=r.dtype).reshape(512,512))
 rows.append(row)
X=x-165*512;Y=y-215*512
z=np.block(rows)[Y-320:Y+321,X-320:X+321]
assert np.array_equal(z[270:371,270:371],a['pixels'][10])
np.savez_compressed(here/'context.npz',pixels=z,xy=a['xy'][10],ref=a['ref'])
print(z.shape,z.min(),z.max(),X,Y)
