from pathlib import Path
import csv
from features import *
from raster import Raster
from restart import recover
import struct,hashlib,collections,os
from archive import url
here=Path.cwd()
from locate import need
os.chdir(here/'../raw')
def recover_range(k,path):
 raw=recover(path.read_bytes())
 if k in [0,2]:raw=recover(raw)
 c=collections.Counter();p=65536;m=unique[k]
 while (p:=raw.find(b'\x78',p))!=-1:
  size=struct.unpack_from('<I',raw,p-4)[0]
  if size in m:c[m[size]-p]+=1
  p+=1
 off,votes=c.most_common(1)[0]
 assert votes>=8 and sum(x>1 for x in c.values())==1,(k,path,off,votes)
 return off,raw,votes
rasters=[Raster(k,0) for k in range(4)]
unique=[]
for k,r in enumerate(rasters):
 assert hashlib.sha256(r.data).hexdigest()==(here/'raw_hashes.txt').read_text().splitlines()[k].split()[0]
 counts=collections.Counter(map(int,r.p[325]))
 unique.append({int(n):int(a)for n,a in zip(r.p[325],r.p[324])if counts[n]==1})
def calc_extent(k):
 with __import__("contextlib").chdir(here):return need(k,rasters[k])
extents=[calc_extent(k) for k in range(4)]
def extent(k):return extents[k]
if __name__=="__main__":
 for k,r in enumerate(rasters):
  b=extent(k);print('tiles',k,len(b),int(min(r.p[324][b])),int(max(r.p[324][b])),np.quantile(r.p[325][b],[0,.5,1]),r.dtype,flush=True)
  for f in sorted(Path('../../north/parts').glob('*-*')):
   a,b=map(int,f.name.split('-'))
   if b-a<15000000:continue
   if (0 if a<714000000 else 1 if a<4911000000 else 2 if a<5073000000 else 3)!=k:continue
   try:o,u,v=recover_range(k,f);print(k,f.name,'offset',o,o+len(u),'delta',a-o,v,flush=True)
   except Exception as exc:print(exc)
