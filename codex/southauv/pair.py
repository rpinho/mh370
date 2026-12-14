from check import *
l,t,u,v,w,h=a['ref0']
L,T,U,V,W,H=a['ref1']
def assign(x,y,n,b):
 k=y//512*int(np.ceil(b/512))+x//512
 d=np.full_like(x,-1)
 for j in np.unique(k):
  sel=k==j
  if f't{n}_{j}'in a:d[sel]=decode(a[f't{n}_{j}'])[y[sel]%512,x[sel]%512]
 return d
out=[]
for g in np.unique(z['ids']):
 m=z['ids']==g
 i,j=parents(z['j'][m],z['i'][m],z['ref'],a['ref1'])
 assert (assign(i,j,1,W)==0).all()
 lon=L+(i+.5)*U;lat=T-(j+.5)*V
 x=np.floor((lon-l)/u).astype(int)
 y=np.floor((t-lat)/v).astype(int)
 def metric(dx,dy):
  return np.sin(np.radians(t-(y+.5+dy)*v-lat)/2)**2+np.cos(np.radians(lat))*np.cos(np.radians(t-(y+.5+dy)*v))*np.sin(np.radians(l+(x+.5+dx)*u-lon)/2)**2
 c=metric(0,0)
 for dx in [-1,0,1]:
  for dy in [-1,0,1]:
   assert (c<=metric(dx,dy)).all()
   d=assign(x+dx,y+dy,0,w)
   row=dict(group=g,dx=dx,dy=dy,n=len(d),repeated=len(x)-len(np.unique(y*int(w)+x)),missing=sum(d<0),blank=sum(d==0),positive=sum(d>0))
   out.append(row)
   if dx==dy==0 or row['missing'] or row['blank']:print(row)
write('paired',out)
