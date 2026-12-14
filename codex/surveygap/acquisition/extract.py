import re
from headers import *
from pathlib import Path
def unpackrange(p):
 b=Path(p).read_bytes()
 for m in re.finditer(b'\x00....',b,re.S):
  if not (m[0][1]^m[0][3]==255 and m[0][2]^m[0][4]==255):continue
  j=m.start()
  try:
   z=zlib.decompressobj(-15,zdict=b'\x00'*32768)
   i=z.decompress(b[j:])
   if len(i)>400000:return i[32768:]
  except:continue
 raise ValueError('skipped')
def valid(v):
 for m in re.finditer(b'\x78[\x01\x5e\x9c\xda]',v):
    i=m.start()
    if i<4:continue
    n=int.from_bytes(v[i-4:i],'little')
    if n<240 or n>530000:continue
    if v[i+n:i+n+4]!=v[i+n-4:i+n]:continue
    try:q=zlib.decompress(v[i:i+n])
    except:continue
    if len(q) in [262144,524288]:yield i,n
