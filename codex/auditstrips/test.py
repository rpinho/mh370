from register import *
from pyproj import Geod
from scipy.ndimage import binary_dilation
d=Geod(ellps='WGS84')
deg,_,dist=d.inv(93.14575,-34.74782,93.14829,-34.74512)
a=np.radians(45-deg)
x1=32+np.sin(a)*dist/3
y1=116+np.cos(a)*dist/3
print('second',x1,y1)
def cos(f,g):
 return np.sum(f*g)/np.sqrt(np.sum(f*f)*np.sum(g*g))
f=filt(read(41))
g=render(41,41,45,3)[68:356,69:741]
iy,ix=np.indices(f.shape)
with open('bands.csv','w')as t,open('features.csv','w')as s:
 w=csv.writer(t);v=csv.writer(s)
 w.writerow('mode xlo xhi score'.split())
 v.writerow('mode gp x y source_peak source_x source_y source_rank map_peak map_x map_y map_rank map_at_source map_at_source_rank annulus_size'.split())
 for mode in ['y','xy']:
  if mode=='xy':
   f=f-gaussian_filter1d(f,6,axis=1);g=g-gaussian_filter1d(g,6,axis=1)
  for l,h in [(20,60),(60,100),(100,120),(120,300),(380,565)]+[(k,k+40) for k in [120,160,200,240,380,420,460,500,540,580,620]]:
   sub=np.s_[32:250,l:h]
   q,r=f[sub],g[sub]
   z=cos(np.clip(q/q.std(),-3,3),np.clip(r/r.std(),-3,3))
   print(mode,l,h,round(z,3));w.writerow([mode,l,h,z])
  for n,x,y in [(20,32.,116.),(21,x1,y1)]:
   r=3*np.hypot(ix-x,iy-y)
   fg=(r<=15)
   bg=(r>=20)&(r<=60)&(ix>=16)&(iy<268)
   def measure(img):
    j,i=np.unravel_index(np.where(fg,img,-np.inf).argmax(),r.shape)
    return [img[j,i],i,j,(img[bg]<img[j,i]).mean()]
   q,b=measure(f),measure(g)
   z=g[q[2],q[1]]
   row=[n,x,y,*q,*b,z,(g[bg]<z).mean(),bg.sum()]
   v.writerow([mode,*row]);print(mode,np.round(row,3))
