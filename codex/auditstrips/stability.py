from register import *
f=filt(read(41))
g=render(41,41,45,3)
with open('profile.csv','w')as out:
 w=csv.writer(out);w.writerow('lo hi dx dy score'.split())
 for l,h in bands:
  a=f[32:250,l:h]
  z=g[52:370,l+20:h+120]
  a=np.clip(a/a.std(),-3,3);z=np.clip(z/z.std(),-3,3)
  def corr(a,b):
   return fftconvolve(a,b[::-1,::-1],mode='valid')
  v=corr(z,a)/np.sqrt((a*a).sum()*corr(z*z,np.ones_like(a)))
  j,i=np.unravel_index(abs(v).argmax(),v.shape)
  print(l, i-50,j-50, v[j,i])
  for q in [.95,.9,.8]:
   y,x=np.where(v>=q*v.max())
   print(q,x.min()-50,x.max()-50,y.min()-50,y.max()-50,len(x))
  for i in range(101):
   j=np.argmax(v[:,i])
   w.writerow([l,h,i-50,j-50,v[j,i]])
