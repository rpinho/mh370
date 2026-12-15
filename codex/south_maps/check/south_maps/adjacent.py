"""Complete the native 200 m disk where a point sits near a block boundary."""
from dense import *
from sample import offsets
def targets():
 r=raster(1)
 for name,x,y in points():
  j,k=r.xy(x,y)
  for u in range((j-42)//512,(j+42)//512+1):
   for v in range((k-39)//512,(k+39)//512+1):
    if u==j//512 and v==k//512:continue
    yield name,u+v*r.cols
def run():
 r=raster(1);a=r.p[324].astype('int64');n=r.p[325].astype('int64')
 delta=np.cumsum(np.where(n<580,n+8,0));rows=[];blocks={}
 original={a['name']:a for a in csv.DictReader(open('ranges.csv'))}
 for name,b in targets():
  off=a[b]-delta[b];start=int(off+704230000+.00029*(off-1430000000)-1020000)
  if name=='38.4_first':start=int(original[name]['start'])
  size=2400000;d=fetch(start,size);z,o,m=locate(recover(d),r,b);blocks[name]=z
  rows.append(dict(name=name,start=start,size=size,sha256=hashlib.sha256(d).hexdigest(),block=b,offset=o,markers=m,decoded=hashlib.sha256(z.tobytes()).hexdigest()))
 save('adj_ranges',rows);np.savez_compressed('adjacent.npz',**blocks)
def crop(name,x,y):
 r=raster(1);j,k=r.xy(x,y)
 xx=j+np.arange(-42,43);yy=k+np.arange(-39,40)
 z=np.full((len(yy),len(xx)),-1)
 with np.load('native.npz') as old,np.load('adjacent.npz') as other:
  for u in np.unique(xx//512):
   for v in np.unique(yy//512):
    a=old[name] if (u==j//512 and v==k//512) else other[name]
    I,J=yy//512==v,xx//512==u
    z[np.ix_(I,J)]=a[np.ix_(yy[I]%512,xx[J]%512)]
 X,Y=offsets(r,x,y,xx,yy)
 return X,Y,z
def test():
 rows=[]
 for name,x,y in points():
  X,Y,z=crop(name,x,y)
  d=np.hypot(X,Y[:,None]);assert min(-X[0]+(X[1]-X[0]),X[-1]+(X[1]-X[0]),Y[0]+(Y[0]-Y[1]),-Y[-1]+(Y[0]-Y[1]))>200
  m=z[d<=200];rows.append(dict(name=name,count=len(m),positive=int((m>0).sum()),blank=int((m==0).sum()),min=int(m.min()),max=int(m.max()),sd=round(m.std(),2)))
 save('native200',rows)
if __name__=='__main__':
 if not Path('adjacent.npz').exists():run()
 test()
