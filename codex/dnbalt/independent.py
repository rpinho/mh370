from regression import *
def test():
 d=np.load('apr.npz');e=np.load('early.npz')
 t=np.load('data.npz')['HGS'][54,::-1].astype(float)
 for h in (0,1):
  data=[]
  for f in (d,e):
   w=(f['h']==h)&(f['q']==0).all((1,2))&(f['x']>=0).all((1,2))&(f['x']<=4095).all((1,2))
   data.append((f['x'][w,::-1].astype(float),f['r'][w].astype(float)*1e9))
  x,y=data[0];a,b=data[1]
  m,z=fit(x,y);err=abs(m*a+z-b)
  assert err.max()<1e-4 and len(a)==20
  low,high=a.min(axis=0),a.max(axis=0)
  outside=(a<x.min(axis=0))|(a>x.max(axis=0))
  print('same orbit early validation HAM',h,'N',len(a),'raw min med max',a.min(),np.median(a),a.max(),'extrapolation count',outside.sum(),'max error',np.max(err),'p99',np.percentile(err,99))
  print('focus overlap',np.sum(((low<=t)&(t<=high))[4:15,45:56]),'bounds',low[9:11,49:52],high[9:11,49:52])
  if h==0:
   lo=np.minimum(low,x.min(axis=0));hi=np.maximum(high,x.max(axis=0))
   print('all overlap',np.sum(((lo<=t)&(t<=hi))[4:15,45:56]),'both flanks',((lo<=t)&(t<=hi))[9:11,49:52])
   print('focus error',err[:,4:15,45:56].max())
if __name__=='__main__':test()
