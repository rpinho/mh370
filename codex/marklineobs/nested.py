from remotezip import *
from zippull import piece
import zlib
def findblock(data):
 for i in range(len(data)-5):
  if data[i]&7!=0: continue
  size,inv=struct.unpack_from('<HH',data,i+1)
  if size ^ inv != 65535 or i+5+size>=len(data):continue
  d=zlib.decompressobj(-15)
  try:y=d.decompress(data[i:],500000)
  except zlib.error: continue
  if d.eof and not d.unused_data and y[-22:-18]==b'PK\x05\x06':return i,y
 raise ValueError('No independently decodable block')
def inner():
 i,y=findblock(Path('raw/auvend').read_bytes())
 z=zipfile.ZipFile(Virtual(y,entries()[0][3]))
 return i,y,z
if __name__=='__main__':
 e=entries()[1][1]
 if not Path('raw/auvend').exists():piece('auvend',e-262144,e-1)
 i,y,z=inner();print(i,len(y),z.namelist(),z.read('metadata.txt'))
