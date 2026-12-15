from archive import *
import zlib,struct
def decompress(part,method):
 return zlib.decompressobj(-15).decompress(part) if method==8 else part
def head(i,n):
 with zipfile.ZipFile(Remote()) as z:
  info=z.infolist()[i]
  with z.open(info) as f:start=f._fileobj.tell()
 s=Remote()
 s.seek(start)
 data=decompress(s.read(n),info.compress_type)
 header=struct.unpack_from('<4s5H3I2H',data)
 offset=30+header[-2]+header[-1]
 print(i,header,data[30:offset][:120])
 img=decompress(data[offset:],header[3])
 print(img[:60],len(img))
 Path(f'{i}.tif').write_bytes(img)
if __name__=='__main__':
 for i in [0,1,2,3]:head(i,2**21)
