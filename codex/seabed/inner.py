from archive import *
class Slice(Remote):
 def __init__(self,start,length):
  self.start=start;self.length=length;self.pos=0
 def seek(self,n,whence=0): self.pos=[0,self.pos,self.length][whence]+n;return self.pos
 def read(self,n=-1):
  r=Remote()
  r.seek(self.start+self.pos)
  data=r.read(min(n,self.length-self.pos) if n>=0 else self.length-self.pos)
  self.pos+=len(data)
  return data
def deep():
 with zipfile.ZipFile(Remote()) as z:
  info=z.infolist()[1]
  with z.open(info) as f:start=f._fileobj.tell()
 return zipfile.ZipFile(Slice(start,info.file_size))
if __name__=='__main__':
 with deep() as z:
  for i in z.infolist():print(i.filename,i.compress_type,i.compress_size,i.file_size,i.header_offset)
