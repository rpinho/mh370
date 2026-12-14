from verify import *
from time import perf_counter
init()
rng=np.random.default_rng(291)
for n in [1000000]:
 for label in ('uniform','coastal'):
  if label=='uniform':x=rng.uniform([17,-37],[66,-2],size=(n,2))
  else:
   seg=np.fromfile(base/'shore.bin',dtype='<f8',offset=8,count=153344*4).reshape(153344,4)
   x=seg[rng.integers(0,len(seg),size=n),:2]+rng.normal(scale=.03,size=(n,2))
  dat=np.column_stack((x,x+rng.normal(scale=.18,size=(n,2))))
  a=np.ascontiguousarray(dat.T,dtype='f8')
  out=np.empty(n);start=perf_counter()
  w.coast_hits(n,*[row.ctypes.data for row in a],out.ctypes.data)
  print(label,n,'seconds',round(perf_counter()-start,5),'hits',int(np.isfinite(out).sum()))
