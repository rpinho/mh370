from model import *
from scipy.signal import fftconvolve
from scipy.ndimage import gaussian_filter
from scipy.optimize import linear_sum_assignment
from scipy.fft import rfftn,irfftn,next_fast_len
def xcorr():
 # Track displacement from its terminal point, truncating positions off the top
 # and retaining only endpoint shifts in the image.
 dims=(760,1180);shape=tuple(next_fast_len(2*d) for d in dims)
 obs=[]
 for p in pixels():
  canvas=np.zeros(shape)
  q=p[(p[:,1]<dims[0])&(p[:,0]<dims[1])]
  canvas[q[:,1],q[:,0]]=1.
  obs.append(rfftn(gaussian_filter(canvas,2.5)))
 result=np.zeros((10,10,3))
 for i,a in enumerate(X):
  q=np.rint(pts(a-a[-1],[0,0,18.95,-.03])).astype(int)
  q=q[(abs(q[:,1])<dims[0])&(abs(q[:,0])<dims[1])]
  b=np.zeros(shape)
  b[q[:,1],q[:,0]]=1.
  f=np.conj(rfftn(b))
  for j,g in enumerate(obs):
   v=irfftn(f*g,s=shape)[:dims[0],:dims[1]]
   y,x=np.unravel_index(np.argmax(v),v.shape)
   result[i,j]=v[y,x]/len(q),x,y
 a,b=linear_sum_assignment(-result[:,:,0])
 print(np.round(result[:,:,0],3))
 for i,j in zip(a,b):
  print(i+1,j+1,*result[i,j])
 return np.stack([b,result[a,b,1],result[a,b,2]],axis=1).astype(int)
if __name__=='__main__':
 np.savetxt('rough.csv',xcorr(),fmt='%d',delimiter=',')
