from area import *
from scipy.signal import correlate
def gates():
 rng=np.random.default_rng(457)
 # Compare cyclic correlation to known translations in a synthetic asymmetric scene.
 offsets=np.arange(-6,7)
 hit=fail=0
 for _ in range(64):
  a=rng.random((64,31,31))>.93
  u=rng.choice(offsets,(64,2))
  b=np.array([np.roll(x,k,axis=(0,1))for x,k in zip(a,u)])
  b=b|(rng.random(b.shape)<.05)
  def score(y):
   z=np.fft.ifft2(np.conj(np.fft.fft2(a))*np.fft.fft2(y)).real
   return np.amax(z,axis=(1,2)),(np.array(np.unravel_index(np.argmax(z.reshape(64,-1),axis=1),(31,31))).T+15)%31-15
  m,k=score(b);hit+=int(np.sum((k==u).all(axis=1)&(m>35)))
  n,_=score(np.roll(b,1,axis=0));fail+=int(sum(n>35))
 print('translations and spurious',hit,fail)
 assert hit==4096 and fail<10
def proj(x,y):
 return (110+(x-86)*719/12,interp1d([-32,-34,-36,-38,-40],[109,252,398,547,701],fill_value='extrapolate')(y))
def reg():
 f=np.load('auv.npz')
 left,top,dx,dy=f['grid']
 z=f['ranges'].astype(int)
 out=np.zeros((771,886))
 for lines in np.array_split(z,48):
  j,a,b=lines.T
  count=b-a
  ii=np.repeat(a-np.cumsum(count)+count,count)+np.arange(sum(count))
  v=np.repeat(j,count)
  x,y=proj(left+(ii+.5)*dx,top-(v+.5)*dy)
  i,k=np.rint(x).astype(int),np.rint(y).astype(int)
  assert i.min()>=0 and i.max()<886 and k.min()>=0 and k.max()<771
  out+=np.bincount(k*886+i,minlength=out.size).reshape(out.shape)
 assert out.sum()==sum(z[:,2]-z[:,1])
 return out
def main():
 gates()
 r=reg()
 coords={x['site']:tuple(int(round(float(w)))for w in proj(float(x['lon']),float(x['lat'])))for x in csv.DictReader(open('sites.csv')) if x['site'] in ['A','B','C','12062']}
 assert len(coords)==4
 X,Y=np.meshgrid(np.arange(886),np.arange(771))
 a,b=coords['A']
 hold=(abs(X-a)<=30)&(abs(Y-b)<=30)
 frame=(Y+.795*X>610)&(Y+.795*X<850)&(Y<741)&(X>43)&(X<720)
 records=[]
 for cut,ang in [(50,22),(32,28),(76,16)]:
  z=classify(np.asarray(Image.open('fig65.jpg')),cut,ang)
  mask=(z>0)&frame;core=binary_erosion(z==1)
  for north in [0,1]:
   use=(~hold)&(Y<430 if north else True)
   # Hold both masks fixed outside the excluded region. Lag = GA pixel minus diagram pixel.
   i,j=np.array(r.shape)//2
   support=(mask&use).astype(float)
   for label,v in [('sqrt',np.sqrt(r)),('any',(r>0).astype(float))]:
    v=v*use
    c=correlate(v,support,mode='same',method='fft')/np.sqrt(np.sum(v*v)*np.sum(support))
    small=c[i-8:i+9,j-8:j+9]
    dy,dx=(int(t-8)for t in np.unravel_index(small.argmax(),small.shape))
    h=[int(z[y-dy,x-dx]==1) for x,y in coords.values()]
    er=[int(core[y-dy,x-dx])for x,y in coords.values()]
    records.append([cut,north,label,dx,dy,round(float(c[i,j]),6),round(float(small.max()),6),*h,*er])
 with open('offsets.csv','w')as f:
  w=csv.writer(f);w.writerow(['span','north','weight','dx','dy','original','best',*coords,*['core_'+k for k in coords]]);w.writerows(records)
 print(coords)
if __name__=='__main__':main()
