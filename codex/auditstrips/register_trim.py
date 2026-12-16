from strip import read,fftconvolve,np,csv,gaussian_filter1d
from scipy.ndimage import gaussian_filter,map_coordinates
from itertools import product
ref={41:(32,116),38:(48,129)}
bands=[(120,300),(380,565)]
def filt(a):
 z=gaussian_filter(a,1.2)
 return z-gaussian_filter1d(z,6,axis=0)
def render(id,site,deg,pitch,sim=False,pad=70):
 x0,y0=ref[id]
 y,x=np.mgrid[-pad:288+pad,-pad:672+pad]
 r=np.radians(deg)
 c,s=np.cos(r),np.sin(r)
 def offs(x,y):
  return -(s*x+c*y)*pitch,(-c*x+s*y)*pitch
 with np.load('map%d.npz'%site) as f:
  a=f['a'].astype(float); i,j,sx,sy=f['meta']
 if sim:
  ry,rx=np.indices(a.shape)
  e,n=(rx-i)*sx,-(ry-j)*sy
  a=map_coordinates(read(id),[y0+(e+n)/np.sqrt(18)+11,x0+(n-e)/np.sqrt(18)-17],order=1,mode='reflect')
  a+=np.random.default_rng(599).normal(0,6,size=a.shape)
 nneg,e=offs(x-x0,y-y0)
 return filt(map_coordinates(a,[j+nneg/sy,i+e/sx],order=1,cval=0))
def align(f,g,b):
 l,h=b
 a=f[72:218,l:h]
 z=g[92:338,l+20:h+120]
 a=np.clip(a/a.std(),-3,3)
 z=np.clip(z/z.std(),-3,3)
 def corr(a,b):
  return fftconvolve(a,b[::-1,::-1],mode='valid')
 v=corr(z,a)/np.sqrt((a*a).sum()*corr(z*z,np.ones_like(a)))
 j,i=np.unravel_index(abs(v).argmax(),v.shape)
 return [i-50,j-50,v[j,i]]
if __name__=='__main__':
 with open('grid_trim.csv','w') as out:
  w=csv.writer(out);w.writerow('page map simulated left right bearing pitch dx dy score'.split())
  for page in [41,38]:
   f=filt(read(page))
   for site,sim in [(page,False),(79-page,False),(page,True)]:
    rows=[[],[]]
    for deg,sc in product([42,45,48],[2.9,3.,3.1]):
     g=render(page,site,deg,sc,sim)
     for k,b in enumerate(bands):
      z=[page,site,int(sim),*b,deg,sc,*align(f,g,b)]
      rows[k].append(z)
      w.writerow(z)
    print('best',*[np.round(max(t,key=lambda x:abs(x[-1])),4)for t in rows])
