from pathlib import Path
from io import BytesIO
import zipfile,json,struct
class Virtual(BytesIO):
 def __init__(self,data,n):
  super().__init__(data)
  self.delta=n-len(data)
 def tell(self):
  return super().tell()+self.delta
 def seek(self,offset,mode=0):
  if mode==0:
   if offset<self.delta:raise ValueError('outside captured piece')
   offset-=self.delta
  return super().seek(offset,mode)+self.delta
def entries(n='end'):
 sz=json.load(open('raw/'+n+'.status'))['contentRange'].split('/')[-1]
 data=Path('raw/'+n).read_bytes()
 z=zipfile.ZipFile(Virtual(data,int(sz)))
 return [(i.filename,i.header_offset,i.compress_size,i.file_size) for i in z.infolist()]
if __name__=='__main__':print(entries())
