"""Read native 5 m GA visualization tiles over byte ranges. Reuses north package helpers."""
import os,sys,re,collections,struct,csv,json,hashlib,subprocess,zlib
from pathlib import Path
import numpy as np
home=Path(__file__).resolve().parent
os.chdir(home)
north=home.parent/'north'
sys.path.insert(0,str(north))
from index import Raster,idx
from restart import recover
from archive import url
contacts={}
for f in json.load(open('../contacts/p2.geojson'))['features']:
 x,y=f['geometry']['coordinates']
 if -36<=y<=-33:
  a=f['properties']; name=a['CONTACT_RE'].split('_')[0]
  contacts[name]=(x,y,a)
def raster(i):
 os.chdir(north)
 try:return Raster(i,0)
 finally:os.chdir(home)
def target(name):
 return 3 if name=='GP-038' else 0 if name in ('FS0056','FE0194','FE0196') else 1
def tiles(r):
 for name,(x,y,a) in contacts.items():
  if idx(r,x,y) is None:continue
  j,k=r.xy(x,y)
  d=280 # >= 1.15km in E/W and >= 1.36km in N/S
  for u in range(max(0,(j-d)//512),min(r.cols,(j+d)//512+1)):
   for v in range(max(0,(k-d)//512),min((r.h+511)//512,(k+d)//512+1)):
    b=u+r.cols*v
    yield name,int(b),int(r.p[324][b]),int(r.p[325][b])
def get(start,size):
 key=Path(f'parts/{start}-{start+size}');key.parent.mkdir(exist_ok=True)
 if (north/key).exists():key=north/key
 if not key.exists():
  data=subprocess.check_output(['curl','-fsSL','--retry','2','--max-time','100','--max-filesize',str(size),'--range',f'{start}-{start+size-1}',url])
  assert len(data)==size
  key.write_bytes(data)
 return key.read_bytes()
def identify(r,raw):
 sizes=r.p[325]
 u,c=np.unique(sizes,return_counts=True)
 unique=set(u[(c==1)&(u>=3000)].tolist())
 # Determine absolute alignment from many independent known tile byte lengths
 candidates={int(sizes[j]):int(r.p[324][j]) for j in np.flatnonzero(sizes>=3000) if sizes[j] in unique}
 hits=collections.Counter()
 for m in re.finditer(b'\x78[\x01\x5e\x9c\xda]',raw):
  p=m.start()
  if p<65536:continue
  n=struct.unpack_from('<I',raw,p-4)[0]
  if n in candidates and p+n+4<len(raw) and raw[p+n-4:p+n]==raw[p+n:p+n+4]:
   hits[candidates[n]-p]+=1
 if not hits:raise ValueError('no matching markers')
 off,votes=hits.most_common(1)[0]
 assert votes>=8 and votes>sum(hits.values())/2,(off,votes,len(hits))
 return off,votes
def scan(r,start,size):
 i=r.i
 part=get(start,size)
 raw=recover(part) if i in (1,3) else recover(recover(part))
 off,votes=identify(r,raw)
 T={}
 for name,b,address,n in tiles(r):
  q=address-off
  if not (q>=65536 and q+n+4<=len(raw)):continue
  assert struct.unpack_from('<I',raw,q-4)[0]==n
  assert raw[q+n-4:q+n]==raw[q+n:q+n+4]
  s=zlib.decompress(raw[q:q+n]);assert len(s)==512*512*r.dtype.itemsize
  path=Path(f'tiles/{i}_{b}.npy');path.parent.mkdir(exist_ok=True)
  a=np.frombuffer(s,dtype=r.dtype).reshape((512,512))
  if path.exists():assert np.array_equal(a,np.load(path))
  else:np.save(path,a)
  T[b]=name
 print(i,start,size,off,len(raw),votes,len(T),','.join(sorted(set(T.values()))),flush=True)
 return [i,start,size,hashlib.sha256(part).hexdigest(),off,len(raw),votes,len(T)]
def missing(r,primary=False):
 for name,b,address,n in tiles(r):
  if primary and r.i!=target(name):continue
  if Path(f'tiles/{r.i}_{b}.npy').exists():continue
  yield name,b,address,n
def dump():
 for i in range(4):
  r=raster(i)
  for name,(x,y,a) in contacts.items():
   items=[(round(addr/1e6,2),n) for nm,b,addr,n in missing(r) if nm==name and (i==target(name) or n>550)]
   if items:print(i,name,'*' if i==target(name) else ' ',items)
if __name__=='__main__':
 if len(sys.argv)==1:dump()
 else:
  r=None
  for row in sys.argv[1:]:
   i,start,size=map(int,row.split(':'))
   if not r or r.i!=i:r=raster(i)
   if start<7000:start*=1000000
   if size<1000:size*=1000000
   result=scan(r,start,size)
   with open('ranges.csv','a') as file:csv.writer(file).writerow(result)
