"""Optional reconstruction from published archive ranges. Pass a copy of sibling north with 1.tif prefix present."""
from pathlib import Path
import sys,os,csv,hashlib,collections,struct,concurrent.futures
here=Path.cwd()
os.chdir(sys.argv[1]);sys.path.insert(0,str(Path.cwd()))
from index import Raster,np
from archive import Remote
from restart import recover
r=Raster(1,0)
assert hashlib.sha256(r.data).hexdigest()==(here/'raw_hashes.txt').read_text().splitlines()[1].split()[0]
lens=collections.Counter(map(int,r.p[325]))
m={int(n):int(offset) for n,offset in zip(r.p[325],r.p[324]) if lens[n]==1}
def get(group):
 row,needed=group

 pos=min(int(r.p[324][j])for j in needed)
 a=pos+round(685313372-.00374*(pos-2494686628))-2000000
 reader=Remote();reader.seek(a);buf=reader.read(5000000)
 data=recover(buf);offsets=collections.Counter();k=65536
 while (p:=data.find(b'\x78',k))!=-1:
  n=struct.unpack('<I',data[p-4:p])[0]
  if n in m:offsets[m[n]-p]+=1
  k=p+1
 off,votes=offsets.most_common(1)[0]
 assert votes>=8 and len([n for n in offsets.values() if n>=2])==1,(row,offsets)
 import zlib
 for j in needed:
  p=int(r.p[324][j])-off;n=int(r.p[325][j])
  assert 65536<p<p+n+4<len(data)
  assert struct.unpack('<I',data[p-4:p])[0]==n
  assert data[p+n-4:p+n]==data[p+n:p+n+4]
  windows[j]=np.frombuffer(zlib.decompress(data[p:p+n]),dtype=r.dtype).reshape(512,512)
 print(row,a,off,votes,len(needed),flush=True)
 return hashlib.sha256(buf).hexdigest()+'  parts/'+str(a)+'-'+str(a+len(buf))
tiles=collections.defaultdict(set);windows={};points=[]
for q in csv.DictReader(open(here/'mapped.csv')):
 assert q['passed']=='1'
 x,y=r.xy(float(q['lon']),float(q['lat']));points.append((x,y))
 for j in [-50,50]:
  for k in [-50,50]:
   row=(y+k)//512
   tiles[row].add(row*r.cols+(x+j)//512)
groups=[]
for row,ids in sorted(tiles.items()):
 for j in sorted(ids,key=lambda i:r.p[324][i]):
  if not groups or groups[-1][0]!=row or int(r.p[324][j])-int(r.p[324][groups[-1][1][0]])>1800000:groups.append((row,[]))
  groups[-1][1].append(j)
print("groups",len(groups),"tiles",sum(map(len,tiles.values())),flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=3)as pool:
 hashes=list(pool.map(get,groups))
(here/'ranges.txt').write_text('\n'.join(hashes)+'\n')
patches=[]
for x,y in points:
 i,j=np.meshgrid(np.arange(x-50,x+51),np.arange(y-50,y+51))
 ids=(j//512)*r.cols+(i//512)
 z=np.empty_like(i,dtype=r.dtype)
 for b in np.unique(ids):
  q=ids==b;z[q]=windows[b][j[q]%512,i[q]%512]
 patches.append(z)
np.savez_compressed(here/'native.npz',pixels=np.array(patches),ref=[r.left,r.top,r.dx,r.dy],xy=np.asarray(points))
