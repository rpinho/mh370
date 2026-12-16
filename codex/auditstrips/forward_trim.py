from register import *
ref.update({34:(219,144),36:(403,144)})
def predict(f,g,b):
 l,h=b
 a=f[72:218,l:h]
 z=g[72+130-110:218+130+110,l+130-35:h+130+35]
 a=np.clip(a/a.std(),-3,3)
 z=np.clip(z/z.std(),-3,3)
 def corr(a,b):
  return fftconvolve(a,b[::-1,::-1],mode='valid')
 v=corr(z,a)/np.sqrt((a*a).sum()*corr(z*z,np.ones_like(a)))
 j,i=np.unravel_index(abs(v).argmax(),v.shape)
 return [i-35,j-110,v[j,i]]
with open('forward_trim.csv','w')as out:
 w=csv.writer(out);w.writerow('page map simulated left right bearing pitch dx dy score predicted_x predicted_y'.split())
 for page in [34,36]:
  f=filt(read(page))
  x,y=ref[page]
  bb=[(120,149),(380,565)] if page==34 else [(120,300),(473,565)]
  if page==34:bb[0]=(80,149) # use full port interval of strip protocol, 120:149 shorter than 50
  for site,sim in [(page,False)]+[(z,False) for z in (34,36,38,41) if z!=page]+[(page,True)]:
   rows=[[],[]]
   for deg,sc in product([42,45,48],[2.9,3.,3.1]):
    g=render(page,site,deg,sc,sim,pad=130)
    for k,b in enumerate(bb):
     dx,dy,score=predict(f,g,b)
     z=[page,site,int(sim),*b,deg,sc,dx,dy,score,x-dx,y-dy]
     rows[k].append(z)
     w.writerow(z)
   for t in rows:
    z=max(t,key=lambda q:abs(q[9]));print(*[round(float(q),4) for q in z])
