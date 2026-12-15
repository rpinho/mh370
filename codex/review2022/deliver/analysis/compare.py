"""Compare display support to public masks and mapped quality examples."""
from measure import *
from plotpoints import points
from scipy import ndimage as nd
from itertools import groupby
def raster(g,X,Y):
 # Horizontal scanlines, half-open in latitude, centers only.
 out=np.zeros((len(Y),len(X)),bool)
 for p in sh.get_parts(g):
  if p.geom_type!='Polygon':continue
  for ring in [p.exterior,*p.interiors]:
   edges=np.array(ring.coords)
   cuts=[[] for _ in Y]
   for (x,y),(u,v) in zip(edges[:-1],edges[1:]):
    if v==y:continue
    a,b=sorted(np.searchsorted(-Y,[-y,-v]))
    js=np.searchsorted(X,x+(Y[a:b]-y)*(u-x)/(v-y))
    for k,i in enumerate(js):cuts[k+a].append(i)
   for k,js in enumerate(cuts):
    js.sort();assert len(js)%2==0
    for a,b in zip(js[::2],js[1::2]):out[k,a:b]^=True
 return out
def grids():
 with np.load('lattice.npz') as f:
  X=f['X'];Y=f['Y'];aa=f['aa'];img=f['image']
 return X,Y,aa,img
def main():
 X,Y,aa,img=grids();base=features()
 old=(img&10)>0;vis=img>0
 rows=[]
 def area(a):return np.count_nonzero(a,axis=1)@aa
 for nm in [10,40]:
  domain=abs(X[None,:]-cx)<span(Y,nm)[:,None]
  for name,p in (list(base.items())+[('early_without_gap',base['early'].difference(base['gap'])),('early_or_oi',base['early'].union(base['oi18'])),('model_early_or_oi',base['model_early'].union(base['model_oi18']))]):
   r=raster(p,X,Y);q=r&domain
   total=area(q)
   if not total:continue
   union=area(q&vis);b=area(q&old)
   rows.append(dict(nm=nm,layer=name,km2=round(total,4),positive=round(union,4),gpdt=round(b,4),blank=round(total-union,4),posOutside=round(area(domain&vis)-union,4),posPct=round(100*union/total,3)))
  # Geodesic test of SE gap.
  for qn,u in [('NE',(X>=cx)&(Y[:,None]>=cy)),('SE',(X>=cx)&(Y[:,None]<cy)),('SW',(X<cx)&(Y[:,None]<cy)),('NW',(X<cx)&(Y[:,None]>=cy))]:
   a=u&domain;total=area(a);union=area(a&vis)
   rows.append(dict(nm=nm,layer=qn,km2=round(total,4),positive=round(union,4),gpdt=round(area(a&old),4),blank=round(total-union,4),posOutside='',posPct=round(100*union/total,3)))
 save('overlap',rows)
def assess():
 X,Y,aa,img=grids();maps=features();rows=[]
 for pt in points():
  x=pt['lon'];y=pt['lat']
  r={k:v for k,v in pt.items() if k not in ['lon','lat']};r.update(lon=round(x,5),lat=round(y,5),NM=round(geo.inv(cx,cy,x,y)[2]/1852,2))
  r.update({k:int(maps[k].contains(sh.Point(x,y))) for k in ['early','gap','review','oi18','model_early','model_oi18']})
  w=np.flatnonzero(abs(Y-y)<.023);z=np.flatnonzero(abs(X-x)<.026)
  a=img[np.ix_(w,z)];lo,la=np.meshgrid(X[z],Y[w])
  d=geo.inv(lo,la,np.full_like(lo,x),np.full_like(la,y))[2]
  for k,mask in [('positive',a>0),('gpdt',(a&10)>0)]:
   r[k+'Nearest']=round(d[mask].min(),1) if mask.any() else ''
   r[k+'BlankNear']=round(d[~mask].min(),1) if (~mask).any() else ''
   for limit in [100,200,500]:
    r[k+str(limit)]=round(mask[d<=limit].mean(),4)
  rows.append(r)
 save('examples',rows)
def prior():
 rows=[];prior=[];maps=features()
 records=list(csv.DictReader(open('data/points.csv')))
 for group,g in groupby(sorted(records,key=lambda r:r['group']),key=lambda r:r['group']):
  sorted_rows=sorted((geo.inv(cx,cy,float(r['lon']),float(r['lat']))[2],j,r) for j,r in enumerate(g))
  d,j,q=sorted_rows[0]
  rows.append(dict(group=group,n=len(sorted_rows),inRadius=sum(v<=74080 for v,j,r in sorted_rows),id=q['id'],lon=q['lon'],lat=q['lat'],nm=round(d/1852,3)))
  for d,j,r in sorted_rows:
   if d>74080:continue
   x=float(r['lon']);y=float(r['lat'])
   X=x+np.arange(-480,481)*5/93000;Y=y-np.arange(-480,481)*5/110900
   img=field(X,Y)
   out=dict(group=group,id=r['id'],lon=x,lat=y,weight=r['weight'],nm=round(d/1852,4))
   out.update({k:int(maps[k].contains(sh.Point(x,y))) for k in ['early','gap','review','model_early','oi18','model_oi18']})
   for rad in [100,250,'cell']:
    m=(abs(X-x)<.02)&(abs(Y[:,None]-y)<.02) if rad=='cell' else np.hypot((X-x)*93000,(Y[:,None]-y)*110900)<=rad
    if group!='core' and rad=='cell':continue
    if rad!='cell' and group=='core':pass
    out['any'+str(rad)]=round(np.mean(img[m]>0),6)
    out['gpdt'+str(rad)]=round(np.mean((img[m]&10)>0),6)
   out['sensor']=int(img[480,480])
   prior.append(out)
 save('prior',rows)
 save('inside',sorted(prior,key=lambda a:-len(a)))
if __name__=='__main__':
 main();assess();prior()
