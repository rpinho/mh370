import os,sys,collections,numpy as np,zlib,struct,hashlib
from pathlib import Path
here=Path.cwd()
os.chdir(sys.argv[1]);sys.path.insert(0,str(Path.cwd()))
from raster import Raster
from restart import recover
out={}
for k in range(4):
 for level in [0,3]:
  r=Raster(k,level)
  out[f'grid{k}_{level}']=[r.left,r.top,r.dx,r.dy,r.w,r.h]
  if k>=2:continue
  if level==3:
   ids=[1305,1317][k];out[f'over{k}']=r.block(ids);continue
  if k==0:files=['parts/492000000-500000000',here/'../raw/AUV'];want=[81948,82310]
  else:files=[here/'../raw/DT'];want=[83445]
  ct=collections.Counter(map(int,r.p[325]))
  tab={int(n):int(b)for n,b in zip(r.p[325],r.p[324]) if ct[n]==1}
  for file,j in zip(files,want):
   buf=Path(file).read_bytes()
   raw=recover(buf)if k else recover(recover(buf))
   counts=collections.Counter();p=65536
   while (i:=raw.find(b'\x78',p))!=-1:
    length=struct.unpack_from('<I',raw,i-4)[0];p=i+1
    if length in tab:counts[tab[length]-i]+=1
   offset,votes=counts.most_common(1)[0]
   n=int(r.p[325][j]);pos=int(r.p[324][j])-offset
   print(file,j,offset,votes,len(raw),pos,n,hashlib.sha256(buf).hexdigest())
   assert votes>=8 and sum(x>1 for x in counts.values())==1
   assert pos>65536 and pos+n+4<len(raw)
   assert n==struct.unpack_from('<I',raw,pos-4)[0] and raw[pos+n-4:pos+n]==raw[pos+n:pos+n+4]
   out[f'native{j}']=np.frombuffer(raw[pos:pos+n],dtype=np.uint8)
np.savez_compressed(here/'sample.npz',**out)
