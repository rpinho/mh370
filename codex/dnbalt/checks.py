from align import *
import csv
def verify():
 d=np.load('data.npz');x=d['HGS'][:,::-1].astype(float);y=d['rad'].astype(float)*1e9
 for k in (0,1):
  a=np.arange(len(x))
  q=(a%4==2*k)&(a!=54);other=(a%4==(2-2*k))&(a!=54)
  def arr(z):
   h=z[q]-z[other].mean(axis=0);h-=h.mean(axis=2,keepdims=True)
   return h.transpose(1,0,2).reshape(16,-1)
  c=np.corrcoef(arr(x),arr(y))[:16,16:]
  print('full 101 columns corrected',k,np.diag(c).min(),np.diag(c).mean())
  assert np.all(c.argmax(axis=1)==np.arange(16))and np.all(np.diag(c)>.95)
 assert x[54,9,49:52].tolist()==[357,383,354]
 assert x[54,10,49:52].tolist()==[358,368,361]
 assert len(np.unique(d['idx']))==202
 assert np.all(x[:,9,50]>=0)
 z=np.load('chips.npz')
 assert np.array_equal(x[54,4:15,35:66],z['x'][0])
 assert np.allclose(y[54,4:15,35:66],z['r'][0].astype(float)*1e9)
 print('Independent direct 31-column and 101-column aligned crops agree')
 for q in [54,100,101]:
  print('scan',q,'raw spike, NASA same, cosets',np.argmax(x[q,9]),np.argmax(y[q,9]),'corr',np.corrcoef(x[q,9],y[q,9])[0,1])
 # conservative count interval if each of two cells and ring median can move by 0.5
 for m in [2.,5.,3.5,24.,9.]:print('DN abs',m,'rounding interval',m-1,m+1)
 print('raw lower / center interval',8/25,10/23)
if __name__=='__main__':verify()
