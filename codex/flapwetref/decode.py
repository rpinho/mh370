import numpy as np,re,calendar,datetime as dt,struct,hashlib
from pathlib import Path
def parse(p):
 data=p.read_bytes()
 head,b=data.split(b'Data:\n')
 h=head.decode()
 n,k,m,l=map(int,re.findall(r'= (\d+)',h)[:4])
 key=p.name
 assert n==calendar.monthrange(int(key[1:5]),int(key[-2:]))[1]and k==1
 assert re.search(r'Int16 '+key[0]+r'\[Time',h)
 assert 'BRAN'+('2020'if key[1:5]<'2010'else'2023')in h
 arr=[];i=0
 for N,t in [(n*k*m*l,'>i4'),(n,'>f8'),(k,'>f8'),(m,'>f8'),(l,'>f8')]:
  assert struct.unpack_from('>II',b,i)==(N,N)
  i+=8;a=np.frombuffer(b,t,N,i);arr.append(a);i+=a.nbytes
 assert len(b)==i
 z,T,H,Y,X=arr
 z=z.reshape(n,m,l)
 return z,T,H,Y,X
if __name__=='__main__':
 for p in [Path('raw/u200005'),Path('raw/v200005'),Path('raw/u201801'),Path('raw/v201801'),Path('../../flapnative/validated/u201409'),Path('../../flapnative/validated/v201409')]:
  z,T,H,Y,X=parse(p)
  print(p,z.shape,T[:2],H,Y[[0,-1]],X[[0,-1]],np.percentile(z,[0,.01,5,50,95,99.99,100]))
  u,c=np.unique(z[0],return_counts=True)
  print(u[c.argmax()],c.max())
