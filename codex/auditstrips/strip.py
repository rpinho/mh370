from PIL import Image
from scipy.ndimage import gaussian_filter1d
from scipy.signal import fftconvolve
import numpy as np,csv
def read(k):
 return np.asarray(Image.open('sonar%d.jpeg'%k).convert('L'),float)
bands=[(80,300),(380,615),(80,190),(190,300),(380,497),(497,615)]
def filtered(k,sigma):
 a=read(k)
 a=a-gaussian_filter1d(a,sigma,axis=0)
 return a
def match(f,g,band):
 def norm(a):
  x=a[32:250,slice(*band)]
  return np.clip(x/x.std(),-3,3)
 a,b=norm(f),norm(g)
 # entry at [dy,dx] compares A(y,x) with B(y+dy,x+dx)
 h,w=a.shape
 def cross(q,r):
  return fftconvolve(q,r[::-1,::-1],mode='full')[h-161:h+160,w-21:w+20]
 ones=np.ones_like(a)
 s=cross(b,a)/np.sqrt(cross(b*b,ones)*cross(ones,a*a))
 i,j=np.unravel_index(s.argmax(),s.shape)
 peak=s[i,j];s[max(0,i-5):i+6,:]=0
 return j-20,i-160,peak,s.max()
if __name__=='__main__':
 with open('matches.csv','w') as out:
  w=csv.writer(out);w.writerow('sigma first second xlo xhi dx dy peak second_peak'.split())
  for sigma in [3,1.5,6]:
   data={k:filtered(k,sigma)for k in [38,41,44]}
   for j,k in [(41,44),(38,41),(38,44)]:
    for b in bands:
     res=match(data[j],data[k],b);w.writerow([sigma,j,k,*b,*res])
     if sigma==3 or (j==41 and b in bands[:2]):print(sigma,j,k,b,np.round(res,3))
