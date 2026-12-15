import numpy as np
from pathlib import Path
from struct import unpack_from as u
def pages(i):
 data=Path(f'{i}.tif').read_bytes()
 assert data[:4]==b'II+\x00'
 o=u('<Q',data,8)[0]
 while o:
  n=u('<Q',data,o)[0]
  t={}
  for j in range(n):
   p=o+8+j*20
   key,k,c,v=u('<HHQQ',data,p)
   dt=np.dtype({1:'u1',2:'u1',3:'<u2',4:'<u4',12:'<f8',16:'<u8'}[k])
   if dt.itemsize*c<=8:v=p+12
   t[key]=np.frombuffer(data,dtype=dt,count=c,offset=v)
  yield t
  o=u('<Q',data,o+8+20*n)[0]
if __name__=='__main__':
 for i in ["probe"]:
  for j,t in enumerate(pages(i)):
   if j==0:print(i,{k:(list(map(float,a[:22])) if k not in [34737,42112,42113] else bytes(a[:400])) for k,a in t.items() if k not in (324,325)})
   print(i,j,t[256][0],t[257][0],t[324].min(),t[324].max(),len(t[324]))
