from scipy import ndimage as nd
from pyproj import Geod,Transformer
import numpy as np
def components(mask,I,J,conn):
 A,_=nd.label(mask,nd.generate_binary_structure(2,conn))
 ids=np.atleast_1d(A[J,I]);q=sorted(set(ids)-{0})
 sides=[A[0],A[:,-1],A[-1],A[:,0]]
 return len(q),int((ids!=0).sum()),[''.join(k for k,a in zip('NESW',sides)if i in a)or 'closed' for i in q]
def inject():
 r=np.random.default_rng(351)
 y,x=np.mgrid[0:13,0:13]
 for j,i in r.integers(4,9,(4096,2)):
  d=np.maximum(abs(y-j),abs(x-i))
  f=d!=3
  assert components(f,i,j,1)==(1,1,['closed'])
  f[j-3,i-3]=1
  assert components(f,i,j,1)==(1,1,['closed'])
  assert components(f,i,j,2)==(1,1,['NESW'])
  f[j-3,i]=1
  assert components(f,i,j,1)==(1,1,['NESW'])
 print('4096 seeded closed, diagonal and opened rings')
def load(n):
 a=np.load(n+'.npz');m=a['ok']
 return *map(float,[a['X'],a['Y'],a['step']]),np.unpackbits(m,count=len(m),axis=1).astype(bool),a['p']
def combine(a,b):
 x,y,s,m,p=a;u,v,h,q,_=b
 assert s==5*h
 z=np.arange(len(m))
 i=np.floor((x-u+s*(z+.5))/h).astype(int);j=np.floor((v-y+s*(z+.5))/h).astype(int)
 center=m|q[np.ix_(j,i)]
 l=int((x-u)//h);t=int((v-y)//h)
 assert min(l,t)>0 and max(l,t)+5*len(m)<len(q)
 anyoverlap=m.copy()
 for k in range(6):
  for w in range(6):
   anyoverlap|=q[t+k:t+k+5*len(m):5,l+w:l+w+5*len(m):5]
 assert np.all(anyoverlap|~center)
 return (x,y,s,center,p),(x,y,s,anyoverlap,p)
def run(n,a):
 x,y,s,m,p=a
 X,Y=Transformer.from_crs(4326,3857,always_xy=True).transform(*p.T)
 I=((X-x)//s).astype(int);J=((y-Y)//s).astype(int)
 assert min(I.min(),J.min(),len(m)-I.max(),len(m)-J.max())*s>40000
 G=Geod(ellps='WGS84');rev=Transformer.from_crs(3857,4326,always_xy=True)
 c=np.cos(np.radians(p[:,1].mean()))
 d=nd.distance_transform_edt(~m)*s*c
 print(n,'EDT range',np.round([d[J,I].min(),d[J,I].max()],1))
 if n in ('depth','back'):
  gaps=[]
  for i,j,(lon,lat) in zip(I,J,p):
   k=int(np.ceil(d[j,i]/(.77*s)))+4
   v,u=np.where(m[j-k:j+k+1,i-k:i+k+1])
   xx,yy=rev.transform(x+(i-k+u+.5)*s,y-(j-k+v+.5)*s)
   gaps.append(G.inv(np.full_like(xx,lon),np.full_like(yy,lat),xx,yy)[2].min())
   assert gaps[-1] < (k-.5)*s*.77
  print('nearest WGS84 m',np.round(gaps,1))
  assert min(gaps)>1000
 for cut in (0,250,500,1000):
  print(cut,*(components(d>cut,I,J,c) for c in (1,2)))
 r=np.random.default_rng(3414)
 ii,jj=r.integers(0,len(m),(2,4096))
 f=nd.binary_fill_holes(m)
 z,_=nd.label(~m);o=np.unique(np.r_[z[0],z[-1],z[:,0],z[:,-1]])
 assert np.array_equal(~f[jj,ii],np.isin(z[jj,ii],o[o!=0]))
 print('4096 random centers, empty, empty over km, closed empty over km',int((~m[jj,ii]).sum()),int((d[jj,ii]>1000).sum()),int(((d[jj,ii]>1000)&f[jj,ii]).sum()))
if __name__=='__main__':
 inject()
 a,b=map(load,['depth','back'])
 for n,k in zip(['depth','back','center','anyoverlap'],[a,b,*combine(a,b)]):run(n,k)
