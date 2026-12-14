from arraydata import *
from raster import Raster
from restart import recover
from archive import url
from pathlib import Path
from collections import Counter
import os,subprocess,hashlib
ids=require()
here=Path.cwd()
z=np.load('tiles.npz')
os.chdir('../raw')
r=Raster(3,0)
assert hashlib.sha256(r.data).hexdigest()=='22c3bb0ee5ff88df540066865207746b5efb54af80f48d595a49a94d23c426d8'
a=5365000000;length=10000000
path=Path(f'parts/{a}-{a+length}')
if not path.exists():
 subprocess.run(['curl','-fsSL','--range',f'{a}-{a+length-1}','--max-filesize',str(length),'--retry','2','--max-time','120',url,'-o',str(path)+'.tmp'],check=True)
 Path(str(path)+'.tmp').rename(path)
buf=path.read_bytes();assert len(buf)==length
raw=recover(buf);c=Counter();p=65536
counts=Counter(map(int,r.p[325]))
m={int(n):int(a)for n,a in zip(r.p[325],r.p[324])if counts[n]==1}
while (p:=raw.find(b'\x78',p))!=-1:
 size=struct.unpack_from('<I',raw,p-4)[0]
 if size in m:c[m[size]-p]+=1
 p+=1
off,votes=c.most_common(1)[0];assert votes>=8 and sum(x>1 for x in c.values())==1
print(path,hashlib.sha256(buf).hexdigest(),off,votes)
out={}
for i,j in sorted(ids):
 k=i*r.cols+j;key='t3_'+str(k)
 if key in z.files:out[key]=z[key];continue
 p=int(r.p[324][k])-off;s=int(r.p[325][k])
 assert 65536<p<p+s+4<len(raw)
 assert struct.unpack_from('<I',raw,p-4)[0]==s and raw[p+s-4:p+s]==raw[p+s:p+s+4]
 assert len(zlib.decompress(raw[p:p+s]))==r.dtype.itemsize*512*512
 out[key]=np.frombuffer(raw[p-4:p+s+4],dtype='u1')
 print(key,p,s)
np.savez_compressed(here/'blocks.npz',ref=z['ref'],**out)
