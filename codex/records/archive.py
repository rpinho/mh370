"""Access public ZIP central directory and selected small files using HTTP range requests."""
import subprocess,io,zipfile,hashlib
from pathlib import Path
url='https://files.ausseabed.gov.au/survey/Southern%20Indian%20Ocean%20(MH370)%20Bathymetry%202017%20150m.zip'
L=202911079
print('Archive size',L)
class Remote(io.RawIOBase):
 def __init__(self): self.pos=0
 def seekable(self): return True
 def seek(self,n,whence=0): self.pos=[0,self.pos,L][whence]+n;return self.pos
 def tell(self):return self.pos
 def read(self,n=-1):
  a=self.pos;b=min(L,a+n) if n>=0 else L
  if b<=a:return b''
  self.pos=b
  if b-a>80000000:raise RuntimeError(f'Skip large file {b-a}')
  key=Path(f'parts/{a}-{b}')
  if not key.exists():
   key.parent.mkdir(exist_ok=True)
   data=subprocess.check_output(['curl','-fsSL','--max-filesize',str(b-a),'--range',f'{a}-{b-1}',url])
   assert len(data)==b-a
   key.write_bytes(data)
  return key.read_bytes()
if __name__=='__main__':
 with zipfile.ZipFile(Remote()) as z:
  for i in z.infolist():print(i.filename,i.compress_type,i.compress_size,i.file_size,i.header_offset)
