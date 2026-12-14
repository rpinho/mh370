import numpy as np, csv,struct,zlib
from pyproj import Geod,Transformer
from functools import lru_cache
from scipy.ndimage import label
g=Geod(ellps='WGS84')
def read(n):return list(csv.DictReader(open(n+'.csv')))
def save(n,rows):
 with open(n+'.csv','w')as f:
  w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
  w.writeheader()
  for r in rows:w.writerow({k:round(float(v),7)if isinstance(v,(np.floating,float))else v for k,v in r.items()})
@lru_cache(None)
def array(n):
 with np.load(n+'.npz')as z:
  L,T,dx,dy,w,h,cols,sz=z['ref'][3]
  out={}
  for key in z.files:
   if not key.startswith('t3_'):continue
   d=z[key].tobytes()
   assert len(d)==8+struct.unpack_from('<I',d,0)[0] and d[-4:]==d[-8:-4]
   raw=zlib.decompress(d[4:-4])
   b=np.frombuffer(raw,'<u2').reshape(512,512)
   out[divmod(int(key.split('_')[-1]),int(cols))]=b
 return L,T,dx,dy,out
def sample(x,y,source='tiles'):
 L,T,dx,dy,out=array(source)
 i=np.floor((T-y)/dy).astype(int);j=np.floor((x-L)/dx).astype(int)
 z=np.full(x.shape,-1,np.int16)
 tile=i//512*1000+j//512
 for token in np.unique(tile):
  key=divmod(int(token),1000);block=out.get(key)
  if block is None:continue
  m=tile==token;z[m]=block[i[m]%512,j[m]%512]
 return z
def transforms(x,y):
 code=f'+proj=aeqd +lat_0={y} +lon_0={x} +datum=WGS84 +units=m'
 return (Transformer.from_crs(code,4326,always_xy=True),Transformer.from_crs(4326,code,always_xy=True))
def xy(a,b,angle=45):
 r=np.radians(angle)
 return a*np.sin(r)+b*np.cos(r),a*np.cos(r)-b*np.sin(r)
def centers():
 L,T,dx,dy,d=array('tiles')
 for n in ['C5','C7','C8']:
  r=next(q for q in read('origins')if q['site']==n)
  x,y=float(r['x']),float(r['y'])
  other=next(q for q in read('pairs')if q['n']==n)
  x1,y1=float(other['x']),float(other['y'])
  i=int((T-y)/dy);j=int((x-L)/dx)
  a=np.arange(i-180,i+181);b=np.arange(j-180,j+181)
  X,Y=np.meshgrid(L+(b+.5)*dx,T-(a+.5)*dy)
  mask,k=label(sample(X,Y)==0,np.ones((3,3)))
  m=mask==mask[180,180];assert mask[180,180]!=0 and not m[[0,-1]].any()and not m[:,[0,-1]].any()
  u,v=X[m].mean(),Y[m].mean()
  az,_,r=g.inv(u,v,x1,y1)
  x2,y2,_=g.fwd(u,v,az,r/2)
  yield n,x2,y2
def require():
 L,T,dx,dy,d=array('tiles')
 ids=set()
 for n,x,y in centers():
  tf,_=transforms(x,y)
  a,b=np.meshgrid(np.arange(-1650,1651,10),np.arange(-950,951,10))
  X,Y=tf.transform(*xy(a,b))
  print(n,x,y,'missing',sum((sample(X,Y)<0).ravel()))
  for theta in [43,45,47]:
   X,Y=tf.transform(*xy(a,b,theta))
   i=np.floor((T-Y)/dy).astype(int)//512;j=np.floor((X-L)/dx).astype(int)//512
   for key in np.unique(i*1000+j):
    k=divmod(int(key),1000)
    ids.add(k)
 return ids
if __name__=='__main__':
 ids=require()
 print(ids-array('tiles')[-1].keys())
