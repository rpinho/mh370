from sample2 import *
from pathlib import Path
import io,h5py
class Range(io.RawIOBase):
 chunk=2**20
 def __init__(self,name,server=False):
  self.root=Path('raw')/(name+'.blocks')
  self.name=name;self.server=server;self.url=u[name];self.cursor=0
  if server:
   self.root.mkdir(exist_ok=True);r=requests.head(self.url,timeout=20);r.raise_for_status()
   (self.root/'info.json').write_text(json.dumps(dict(url=self.url,size=int(r.headers['Content-Length']),etag=r.headers['ETag']),indent=2)+'\n')
  info=json.loads((self.root/'info.json').read_text());self.size=info['size'];self.etag=info['etag'];assert info['url']==self.url
 def seek(self,offset,whence=0):
  self.cursor=offset+[0,self.cursor,self.size][whence]
  return self.cursor
 def tell(self):return self.cursor
 def readinto(self,buf):
  end=min(self.cursor+len(buf),self.size);i=0
  while self.cursor<end:
   part=self.cursor//self.chunk
   p=self.root/str(part);start=part*self.chunk;stop=min(start+self.chunk,self.size)
   if not p.exists():
    assert self.server
    r=requests.get(self.url,headers={'Range':f'bytes={start}-{stop-1}'},timeout=20)
    assert r.status_code==206 and r.headers['Content-Range']==f'bytes {start}-{stop-1}/{self.size}'and r.headers['ETag']==self.etag and len(r.content)==stop-start
    p.write_bytes(r.content)
   n=min(stop,end)-self.cursor
   with p.open('rb')as f:f.seek(self.cursor-start);buf[i:i+n]=f.read(n)
   i+=n;self.cursor+=n
  return i
def retrieve(name):
 with h5py.File(Range(name,True),'r')as h:
  print(name,list(h),flush=True)
  for k in ['TIME','LATITUDE','LONGITUDE']:
   print(name,k,h[k].shape,h[k][:].min(),flush=True)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(2)as p:list(p.map(retrieve,[k for k in u if 'AD_'in k]))
