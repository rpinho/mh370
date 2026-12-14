from fetch import *
from zipfile import ZipFile
import zlib,struct,rasterio
def start(s):return sum(struct.unpack_from('<HH',s,26))+30
def unpack(s):
 assert s.startswith(b'PK\x03\x04')
 j=start(s);v=s[j:]
 return zlib.decompressobj(-15).decompress(v) if s[8]==8 else v
def detail(p):
 s=p.read_bytes()
 while s.startswith(b'PK\x03\x04'):
    print(p,s[30:start(s)])
    s=unpack(s)
 print(len(s),s[:60])
 if s[:2]==b'II':
    with rasterio.MemoryFile(s) as f:
      with f.open()as r:print(p,r.bounds,r.transform,r.shape,r.nodata,r.mask_flag_enums)
