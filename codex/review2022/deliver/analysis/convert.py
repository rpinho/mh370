"""Rebuild display masks from published TIFF blocks. No high-resolution quality information."""
import csv,sys,re,json,os,struct,zlib,hashlib,subprocess
from pathlib import Path
from collections import Counter
import numpy as np,pyproj
from raster import Raster
home=Path(__file__).resolve().parent
os.chdir(home)
data=home/'data'
root=home.parent.parent
parts=home.parent/'parts'
parts.mkdir(exist_ok=True)
url='https://files.ausseabed.gov.au/survey/MH370-Phase2-SOnarImagery-Backscatter-5m-2018.zip'
base=[(92,14680064),(714459535,58720256),(4911292538,6291456),(5073699484,13631488)]
plan=[(2,4944292468,20000000),(0,169000000,23000000),(1,1690000000,24000000)]+[(3,k*1000000,n*1000000) for k,n in [(5246,37),(5282,37),(5318,37),(5354,37),(5390,27),(5416,17),(5432,14),(5449,15)]]
def fetch(start,size):
 p=Path(f'{start}-{start+size}')
 for basepath in [parts,root/'north'/'parts',root/'fields'/'parts',root/'seabed'/'parts']:
  if (basepath/p).exists():return (basepath/p).read_bytes()
 buf=subprocess.check_output(['curl','-fsSL','--retry','2','--max-time','120','--max-filesize',str(size),'--range',f'{start}-{start+size-1}',url])
 assert len(buf)==size
 (parts/p).write_bytes(buf)
 return buf
def head(i):
 # Existing full TIFF prefix or rebuild into this directory.
 p=Path(f'{i}.tif')
 if not p.exists() and (root/'north'/p).exists():
  os.chdir(root/'north')
  try: return [Raster(i,level) for level in (0,3)]
  finally:os.chdir(home)
 if not p.exists():
  a=fetch(*base[i]);s=zlib.decompressobj(-15).decompress(a) if i in [0,2] else a
  d=30+sum(struct.unpack_from('<HH',s,26))
  p.write_bytes(zlib.decompressobj(-15).decompress(s[d:]))
 return [Raster(i,level) for level in (0,3)]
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
def locate(r,v):
 sizes=r.p[325]
 u,count=np.unique(sizes,return_counts=True)
 unique=set(u[(count==1)&(u>=3000)].tolist())
 lut={int(sizes[j]):int(r.p[324][j]) for j in np.flatnonzero(sizes>=3000) if sizes[j] in unique}
 votes=Counter()
 for m in re.finditer(b'\x78[\x01\x5e\x9c\xda]',v):
  j=m.start()
  if j<65536:continue
  n=struct.unpack_from('<I',v,j-4)[0]
  if n in lut and j+n+4<=len(v) and v[j+n-4:j+n]==v[j+n:j+n+4]:
   votes[lut[n]-j]+=1
 k,n=votes.most_common()[0]
 assert n>=8 and n>sum(votes.values())/2
 return k,n
def needed(r):
 ids=np.arange(len(r.p[324]));x=r.left+((ids%r.cols)*512+256)*r.dx;y=r.top-((ids//r.cols)*512+256)*r.dy
 d=pyproj.Geod(ellps='WGS84').inv(x,y,np.full_like(x,95.3),np.full_like(x,-33.177))[2]
 return ids[d<74100+(2200 if r.w>50000 else 18000)]
def digest(b):return hashlib.sha256(b).hexdigest()
def save(file,rows):
 with open(file+'.csv','w') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def main():
 ranges=[];headers={};tiles=[]
 for i in [2,0,1,3]:
  r,t=head(i)
  headers[i]=dict(cols=r.cols,w=r.w,h=r.h,x=r.left,y=r.top,dx=r.dx,dy=r.dy,sha256=digest(r.data),ow=t.w,oh=t.h,ocols=t.cols)
  # Accurate regional overview data.
  view={str(b):t.block(int(b)) for b in needed(t)}
  np.savez_compressed(data/f'view{i}.npz',**view)
  a=r.p[324];sizes=r.p[325]
  ids=needed(r);wanted=set(ids.tolist());saved={};fetched={}
  for j,start,size in plan:
   if i!=j:continue
   b=fetch(start,size);v=recover(b)
   if i in (0,2):v=recover(v)
   off,n=locate(r,v);count=0
   for k in sorted(wanted):
    m=int(sizes[k]);j=int(a[k])-off
    if j<65536 or j+m+4>len(v):continue
    assert struct.unpack_from('<I',v,j-4)[0]==m and v[j+m-4:j+m]==v[j+m:j+m+4]
    raw=zlib.decompress(v[j:j+m])
    assert len(raw)==512**2*r.dtype.itemsize
    im=np.frombuffer(raw,dtype=r.dtype)
    positive=(im>0)&(im<256)
    if k in fetched:assert fetched[k]==digest(raw)
    else:
     if positive.any():saved[str(k)]=np.packbits(positive)
     fetched[k]=digest(raw);count+=1
     tiles.append(dict(i=i,tile=k,bytes=m,lo=im.min(),hi=im.max(),positive=positive.sum(),sha256=fetched[k]))
   ranges.append(dict(i=i,start=start,size=size,sha256=digest(b),offset=off,expanded=len(v),markers=n,decoded=count))
   print(ranges[-1],flush=True)
  print('layer',i,'needed',len(wanted),'decoded',len(fetched),'positive',len(saved),'missing',Counter(int(sizes[k]) for k in wanted-set(fetched)).most_common(6),flush=True)
  missing=[k for k in wanted-set(fetched) if int(sizes[k]) not in (276,543,544)]
  if missing:print('MISSING',min(int(a[k]) for k in missing),max(int(a[k]) for k in missing),len(missing),flush=True)
  np.savez_compressed(data/f'mask{i}.npz',**saved)
  save('data/ranges',ranges);save('data/tiles',tiles)
  (data/'headers.json').write_text(json.dumps(headers,indent=2))
if __name__=='__main__':main()
