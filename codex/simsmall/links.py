from fields import *
from groups import *
from locate import *
from pyproj import Transformer
def vectors(p,m,t,theta,sign):
 f,v,_,_=curve(p,m)
 times=t[:,None]+delay*np.arange(2)
 q=f(times);q[...,:2]-=p[-1,:2]
 return rotate(q,theta[:,None],sign[:,None]),rotate(v(times),theta[:,None],sign[:,None])
def testbase():
 grids=[]
 for k,p in data():
  if k not in (3,4,5):continue
  window={3:(542.,551.),4:(406.,415.),5:(1865.,1874.)}[k]
  time,angle=np.meshgrid(np.arange(*window,.125),np.arange(0,720,15.))
  t=time.ravel();a=angle.ravel();s=np.where(a>=360,-1,1)
  q,v=vectors(p,'s2',t,a,s)
  grids.append((t,a%360,s,np.full(len(t),k),q,v))
 return tuple(np.concatenate(arr)for arr in zip(*grids))
def signed(q,tf):
 z=shp.transform(q,tf.transform,interleaved=False)
 pt=shp.Point(0,0)
 return (-1 if z.contains(pt)else 1)*pt.distance(z.boundary if 'Polygon'in z.geom_type else z)/1000
def compare():
 z=outlines('areas');o=outlines('oi_coverage')
 curves={'web18':shp.union_all(z[6:11]),'other18':o[0],'web25':z[25],'other25':shp.union_all([o[i]for i in [2,3,6]]),'othertracks':shp.union_all([o[i]for i in [4,5,7]]),'gap':z[1]}
 t,angle,s,k,q,v=testbase();out=[];results=[]
 for n,x,y in candidates():
  tf=Transformer.from_crs(4326,f'+proj=aeqd +lat_0={y} +lon_0={x} +datum=WGS84 +units=m',always_xy=True)
  dist={tag:signed(z,tf)for tag,z in curves.items()}
  scores=[]
  for ep in ['hermite','linear']:
   bm,ok=necessary((x,y),ep,2000)
   lower=bm[ok].max(-1).min()
   b,f=exact(x,y,q,v,ep);h=freq(f,f);strict=freq(f,f,True);zeta=abs(margins(b)).max((1,2));scores.append((h,strict,zeta))
   j=np.argmin(np.maximum(h/30+1,zeta))
   results.append(dict(n=n,ep=ep,zmin=lower,t=t[j],theta=angle[j],sign=s[j],k=k[j],b0=b[j,0],b1=b[j,1],f0=f[j,0],f1=f[j,1],z=zeta[j],resid=h[j],strict=strict[j]))
  H,W,Z=np.max(np.stack(scores),0)
  peak=next(row for row in read('components')if float(row['x'])==x and float(row['y'])==y)
  out.append(dict(n=n,x=x,y=y,min_us=round(float(peak['us']),3),primary=int(n[1:])<=10,overview=peak['rpeak'],passed=sum((H<=0)&(Z<=1)),narrow=sum((W<=0)&(Z<=1)),**dist))
  print(n,round(lower,2),sum((H<=0)&(Z<=1)),sum((W<=0)&(Z<=1)),*[round(v,2)for v in dist.values()])
 save('outline',out);save('results',results)
if __name__=='__main__':compare()
