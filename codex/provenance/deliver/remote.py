"""Bounded HTTP Range reader for selected HDF5 windows."""
from grids import *
import io,sys
sys.path.insert(0,'lib')
import numpy as np,h5py
p=pathlib.Path
class Reader(io.RawIOBase):
 def __init__(self,k,offline=False):
  self.k=k
  self.pos=0
  self.offline=offline
  if not p(k+'.head').exists():probe(k)
  self.n=int(re.search(r'Content-Range: bytes 0-65535/(\d+)',p(k+'.head').read_text(),re.I)[1])
  self.folder=p('parts')/k
  self.folder.mkdir(exist_ok=True,parents=True)
  self.b=131072
  self.look={}
 def tell(self):return self.pos
 def seek(self,o,d=0):self.pos=[0,self.pos,self.n][d]+o;return self.pos
 def seekable(self):return True
 def readable(self):return True
 def get(self,a,b):
  if a>=b:return b''
  path=self.folder/f'{a}-{b}'
  if not path.exists():
   if self.offline:return bytes(b-a)
   print('GET',self.k,a,b-a,flush=True)
   data=subprocess.check_output(['curl','--retry','2','--max-time','50','-fsSL','-r',f'{a}-{b-1}','--max-filesize',str(b-a),urls[self.k]])
   assert len(data)==b-a
   path.write_bytes(data)
  return path.read_bytes()
 def read(self,n=-1):
  a=self.pos;b=min(self.n,self.n if n<0 else a+n)
  self.pos=b
  if self.offline and a<65536 and b<=65536:return p(self.k+'.start').read_bytes()[a:b]
  if b<=a:return b''
  if b-a>10000000:raise ValueError('Too many bytes')
  data=[]
  for i in range(a//self.b,b//self.b+1):
   off=i*self.b
   if off==b:break
   if i not in self.look:self.look[i]=self.get(off,min(self.n,off+self.b))
   data.append(self.look[i][max(0,a-off):min(self.b,b-off)])
  return b''.join(data)
 def readinto(self,b):
  d=self.read(len(b));b[:len(d)]=d;return len(d)
if __name__=='__main__':
 for k in ('G26','G25','T25','S24','S27','B27'):
  r=Reader(k,True)
  with h5py.File(r,'r') as f:
   print(k,[(n,d.shape,d.dtype,d.chunks,d.id.get_offset()) for n,d in f.items()])
