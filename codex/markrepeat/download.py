"""From work/markrepeat run python3 -Bu src/download.py, only for re-acquisition."""
from ranges import *
import zlib,zipfile,shutil
meta=zipfile.ZipFile('../surveygap/raw/z').infolist()
def fill(a,b):
 out=[]
 for f in ['../north/parts','../simsmall/raw/parts','../simmap/raw/parts','../seabed/parts','../surveygap/raw/parts','../turncomplete/raw/parts','raw/parts']:
  for p in Path(f).glob('*-*'):
   if not all(x.isdigit() for x in p.name.split('-')):continue
   l,r=map(int,p.name.split('-'))
   if l<b and a<r and r-l==p.stat().st_size:out.append((l,r,p))
 missing=[];i=a
 for l,r,p in sorted(out)+[(b,b,None)]:
  while i<l:
   j=min(i+16000000,l)
   missing.append((i,j));i=j
  i=max(i,r)
 print('MB to fetch',sum(j-i for i,j in missing)/1e6,flush=True)
 with ThreadPoolExecutor(4)as ex:
  out.extend((x,y,p)for (x,y),p in zip(missing,ex.map(fetch,missing)))
 return sorted(out)
for k in [0,1]:
 import struct
 info=meta[k];o=info.header_offset;h=Path(f"../surveygap/raw/parts/{o}-{o+1500000}").read_bytes();assert h[:4]==b"PK\x03\x04"
 n,e=struct.unpack_from("<HH",h,26);assert h[30:30+n]==info.filename.encode()
 a=o+30+n+e;b=a+info.compress_size
 assert b==meta[k+1].header_offset
 path=Path('raw',f'phase{k}.tif')
 if path.exists():continue
 pieces=fill(a,b)
 tree=zlib.decompressobj(-15) if info.compress_type==8 else None
 assert info.compress_type in [0,8]
 i=a;crc=0
 with open('raw/current.zip','wb')as fp:
  for l,r,p in pieces:
   if i>=r or i>=b:continue
   assert l<=i
   with p.open('rb')as h:
    h.seek(i-l);block=h.read(min(r,b)-i)
   i+=len(block)
   if tree:block=tree.decompress(block)
   crc=zlib.crc32(block,crc);fp.write(block)
  assert i==b and (tree is None or tree.eof) and fp.tell()==info.file_size and crc==info.CRC
 with zipfile.ZipFile('raw/current.zip')as z:
  t,=[f for f in z.namelist()if f.lower().endswith('.tif')]
  with z.open(t)as stream,open('raw/current.tif','wb')as h:shutil.copyfileobj(stream,h,2**20)
 Path('raw/current.tif').rename(path)
 Path('raw/current.zip').unlink()
 print('verified',k,path,flush=True)
