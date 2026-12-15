from download import fetch
import zlib,numpy as np,struct
def recover(data):
 # Byte-aligned stored blocks, LEN/NLEN fields are one's complements.
 a=np.frombuffer(data[:(len(data)//2)*2],dtype='<u2')
 out=[]
 for skip in [0,1]:
  v=np.frombuffer(data[skip:skip+((len(data)-skip)//2)*2],dtype='<u2')
  indices=np.where(((v[:-1]^v[1:])==65535)&(v[:-1]>=8000))[0]*2+skip
  out.extend([int(i) for i in indices if i>0 and data[i-1]==0])
 for offset in sorted(out)[:50]:
  stream=zlib.decompressobj(-15,zdict=bytes(32768))
  try:raw=stream.decompress(data[offset-1:],65000000)
  except zlib.error:continue
  if len(raw)>1000000:return raw
 raise ValueError('could not restart')
if __name__=='__main__':
 from index import *
 for i in [1,0,2]:
  f=fetch(i);print(i,len(f),flush=True)
  raw=recover(f) if i==1 else recover(recover(f))
  r=Raster(i,0)
  b=idx(r,*coords['B'])
  print('recovered',len(raw),'size',raw.find(struct.pack('<I',r.p[325][b])+b'\x78'))
  print('neighbors')
  for j in range(-5,6):
   print([(int(n),raw.find(struct.pack('<I',n)+b'\x78')) for n in r.p[325][b+j*r.cols-2:b+j*r.cols+3] if n>1000])
