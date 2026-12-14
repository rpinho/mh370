from layout import needed
import os,sys,hashlib,zlib,struct,collections
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
save=Path.cwd()
os.chdir(sys.argv[1]);sys.path.insert(0,str(Path.cwd()))
from index import Raster,np
from archive import Remote
from restart import recover
def digest(b):return hashlib.sha256(b).hexdigest()
def read(pair):
 i,a,n=pair
 src=Remote();src.seek(a);buf=src.read(n);assert len(buf)==n
 raw=recover(buf) if i else recover(recover(buf))
 r=rs[i];m=unique[i];offsets=collections.Counter();k=65536
 while (p:=raw.find(b'\x78',k))!=-1:
  l=struct.unpack('<I',raw[p-4:p])[0];k=p+1
  if l in m:offsets[m[l]-p]+=1
 off,votes=offsets.most_common(1)[0]
 print(a,'offset',off,'to',off+len(raw),'diff',a-off,'votes',votes)
 assert votes>=8 and sum(1 for q in offsets.values() if q>1)==1
 return i,a,n,digest(buf),off,raw
rs=[Raster(i,0)for i in (0,1)];unique=[]
for r in rs:
 lens=collections.Counter(map(int,r.p[325]))
 unique.append({int(n):int(offset)for n,offset in zip(r.p[325],r.p[324])if lens[n]==1})
ranges=[(0,428000000,8000000),(0,492000000,8000000),(1,3200407733,5000000),(1,3555000000,6000000),(1,3575000000,6000000)]
with ThreadPoolExecutor(4)as pool: data=list(pool.map(read,ranges))
z=dict(np.load(save/'blank.npz'))
out={}
for i,r in enumerate(rs):
 out['ref'+str(i)]=[r.left,r.top,r.dx,r.dy,r.w,r.h]
 for j in needed(r,z):
  b=int(r.p[324][j]);n=int(r.p[325][j])
  match=[raw[b-off-4:b-off+n+4]for index,a,length,sha,off,raw in data if index==i and b-off>65536 and b-off+n+4<len(raw)]
  assert len(match)==1,(i,j,b)
  v=match[0]
  assert struct.unpack('<I',v[:4])[0]==n and v[-8:-4]==v[-4:] and len(zlib.decompress(v[4:-4]))==512**2
  out[f't{i}_{j}']=np.frombuffer(v,np.uint8)
np.savez_compressed(save/'tiles.npz',**out)
(save/'ranges.txt').write_text(''.join(f'{sha}  parts/{a}-{a+n}\n'for index,a,n,sha,off,raw in data))
