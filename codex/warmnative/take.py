"""Optional reconstruction from published archive ranges. Pass a copy of sibling north with 1.tif prefix present."""
from pathlib import Path
import sys,os,csv,hashlib,collections,struct
here=Path.cwd()
os.chdir(sys.argv[1]);sys.path.insert(0,str(Path.cwd()))
from index import Raster,np
from restart import recover
r=Raster(1,0)
assert hashlib.sha256(r.data).hexdigest()==(here/'raw_hashes.txt').read_text().splitlines()[1].split()[0]
lens=collections.Counter(map(int,r.p[325]))
m={int(n):int(offset) for n,offset in zip(r.p[325],r.p[324]) if lens[n]==1}
def get(orig):
 a=int(orig.name.split('-')[0]);buf=orig.read_bytes()
 assert hashlib.sha256(buf).hexdigest()==old[orig]
 data=recover(buf);offsets=collections.Counter();k=65536
 while (p:=data.find(b'\x78',k))!=-1:
  n=struct.unpack('<I',data[p-4:p])[0]
  if n in m:offsets[m[n]-p]+=1
  k=p+1
 off,votes=offsets.most_common(1)[0]
 assert votes>=8 and len([n for n in offsets.values() if n>=2])==1,(row,offsets)
 import zlib
 end=off+len(data)
 for j in sorted(set().union(*tiles.values())):
  p=int(r.p[324][j])-off;n=int(r.p[325][j])
  if not 65536<p<p+n+4<len(data):continue
  assert struct.unpack('<I',data[p-4:p])[0]==n
  assert data[p+n-4:p+n]==data[p+n:p+n+4]
  tile=np.frombuffer(zlib.decompress(data[p:p+n]),dtype=r.dtype).reshape(512,512)
  if j in windows:assert np.array_equal(tile,windows[j])
  windows[j]=tile
 print(a,off,votes,flush=True)
 return hashlib.sha256(buf).hexdigest()+'  parts/'+str(a)+'-'+str(a+len(buf))
tiles=collections.defaultdict(set);windows={};points=[]
for q in csv.DictReader(open(here/'mapped.csv')):
 assert q['passed']=='1'
 x,y=r.xy(float(q['lon']),float(q['lat']));points.append((x,y))
 for j in [-50,50]:
  for k in [-50,50]:
   row=(y+k)//512
   tiles[row].add(row*r.cols+(x+j)//512)
previous=(here/sys.argv[2]).resolve() if len(sys.argv)>2 else Path.cwd()
old={previous/k:d for d,k in [r.split()for r in (here/'old.txt').read_text().splitlines()]}
print('required',len(set().union(*tiles.values())))
hashes=[]
for key in old:
 hashes.append(get(key))
assert len(old)==15 and len(windows)==23 and set(windows)==set().union(*tiles.values())
print('reused',len(windows))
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
