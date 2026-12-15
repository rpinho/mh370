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
def get(start,size):
 key=Path(f'parts/{start}-{start+size}');key.parent.mkdir(exist_ok=True)
 if (north/key).exists():key=north/key
 elif (home.parent/'fields'/key).exists():key=home.parent/'fields'/key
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
