import datetime as dt
from pathlib import Path
import numpy as np
raw=Path('../raw')
def grid(k):
 h=(k=='h')
 hd,data=(raw/(k+'grid'+('' if h else 'wide'))).read_bytes().split(b'Data:\n')
 i=0;fields=[]
 for dtype in ['>i4']+['>f8']*4:
  n,m=np.frombuffer(data,'>i4',2,i);i+=8
  assert n==m>0
  v=np.frombuffer(data,dtype,n,i).astype('f8');i+=n*np.dtype(dtype).itemsize
  fields.append(v)
 assert i==len(data)
 f,t,d,y,x=fields
 f=f.reshape((len(t),len(y),len(x)))
 assert d[0]==(0 if h else 2.5)
 t=(t-(dt.date(2014,3,8)-dt.date(2000 if h else 1979,1,1)).days*(24 if h else 1))*(1 if h else 24)
 return t,y,x,f*(.001 if h else .001678518)+(20 if h else 45)
if __name__=='__main__':
 for k in ['h','b']:
  t,y,x,f=grid(k);print(k,t[[0,-1]],y[[0,-1]],x[[0,-1]],f.min(),f.max())
