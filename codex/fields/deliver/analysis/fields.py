"""Contact context, geographic checks and compact component counts."""
from fetch import *
from scipy import ndimage as nd
from scipy.spatial import cKDTree
import pyproj,shapely as sh
sys.path.insert(0,'../timing')
from timing import nearest,Case
geo=pyproj.Geod(ellps='WGS84')
layers=['AUV','DeepTow','DHJ','GoPhoenix']
def save(label,rows):
 with open(label+'.csv','w') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]))
  w.writeheader();w.writerows(rows)
def masks():
 fs=json.load(open('../north/areas.geojson'))['features']
 def area(f):return sh.geometry.shape(f['geometry']).buffer(0)
 d={k:area(fs[i]) for k,i in [('underwater',0),('gap',1),('site1',6),('ops25',25),('review22',28)]}
 d['blocks']=sh.union_all([area(fs[i]) for i in (2,3,4,5)])
 for f in ('dt','dh','ph'):
  d[f]=area(json.load(open('../seabed/'+f+'.geojson'))['features'][0])
 for file,groups in [('atsb_coverage',{'prior':{'deeptow','dhj','gophoenix','auv'}}),('oi_coverage',{'oi18':{'oi2018'},'oi25':{'oi2025p0','oi2025p1','oi2025p2'}})]:
  fs=json.load(open('../mh370/'+file+'.geojson'))['features']
  for k,l in groups.items():d[k]=sh.union_all([area(f) for f in fs if f['properties']['layer'] in l])
 tr=pyproj.Transformer.from_crs(4326,'+proj=laea +lat_0=-35 +lon_0=93 +datum=WGS84 +units=m',always_xy=True)
 d={k:sh.transform(sh.segmentize(v,.01),tr.transform,interleaved=False) for k,v in d.items()}
 rows=[]
 for name,(x,y,a) in contacts.items():
  p=sh.Point(*tr.transform(x,y))
  archive=json.load(open('../contacts/p2.geojson'))['features']
  neighbors=sorted((geo.inv(x,y,*t['geometry']['coordinates'])[2],t['properties']['CONTACT_RE']) for t in archive if t['properties']['FID']!=a['FID'])
  row=dict(name=name,lon=x,lat=y,near=neighbors[0][1],metres=round(neighbors[0][0]),within2km=sum(dist<2000 for dist,k in neighbors),reacq=a['Reacquisit'].strip())
  for k,q,z in [('nominal',Case(),0),('minus',Case(),-1),('plus',Case(),1),('low',Case(h=5000),0)]:row[k]=round(nearest((x,y),q,z)[0],2)
  for k,m in d.items(): row[k]=round(p.distance(m.boundary)*(-1 if m.covers(p) else 1),1)
  rows.append(row)
 save('geometry',rows)
def crop(name,r):
 x,y,a=contacts[name]
 j,k=r.xy(x,y)
 if not(0<=j<r.w and 0<=k<r.h):return None
 d=280
 i,jj=np.arange(k-d,k+d+1),np.arange(j-d,j+d+1)
 z=np.full((len(i),len(jj)),-1,dtype=np.int32)
 for u in np.unique(i//512):
  for v in np.unique(jj//512):
   if min(u,v)<0 or u>=((r.h+511)//512) or v>=r.cols:continue
   b=u*r.cols+v
   path=Path(f'tiles/{r.i}_{b}.npy')
   if not path.exists():
    assert int(r.p[325][b]) in (276,543,544)
    continue
   block=np.load(path)
   I,J=(i//512==u),(jj//512==v)
   z[np.ix_(I,J)]=block[np.ix_(i[I]%512,jj[J]%512)]
 if target(name)==r.i:assert z.min()>=0
 lon=r.left+(jj+.5)*r.dx;lat=r.top-(i+.5)*r.dy
 X=(lon-x)*geo.inv(x,y,x+r.dx,y)[2]/r.dx
 Y=(lat-y)*geo.inv(x,y,x,y+r.dy)[2]/r.dy
 # Positive display support, distinct from any survey claim. 256 is DHJ nodata.
 ok=(z>0)&(z<256)
 return z.astype(float),ok,X,Y
def patches(resid,good,X,Y,thr):
 groups,n=nd.label((resid>=thr)&good,np.ones((3,3)))
 size=np.bincount(groups.ravel())
 ids=np.flatnonzero((size>=2)&(size<=50)&(np.arange(len(size))>0))
 if not len(ids):return np.zeros((0,2))
 loc=np.array(nd.maximum_position(resid,groups,ids)).reshape((-1,2))
 y,x=loc.T
 xy=np.column_stack([X[x],Y[y]])
 tree=cKDTree(xy);keep=np.ones(len(ids),bool)
 for i in np.argsort(-resid[y,x],kind='stable'):
  if keep[i]:keep[tree.query_ball_point(xy[i],20)]=False;keep[i]=True
 return xy[keep]
def scores(z,ok,X,Y,thr):
 sig=[25/(Y[0]-Y[1]),25/(X[1]-X[0])]
 support=nd.gaussian_filter(ok.astype(float),sig)
 bg=nd.gaussian_filter(z*ok,sig)/np.maximum(support,1e-8)
 good=ok&(support>.95)
 a=(z-bg)[good];m=np.median(a);s=1.4826*np.median(np.abs(a-m))
 assert s>0
 resid=(z-bg-m)/s
 p=patches(resid,good,X,Y,thr);n=patches(-resid,good,X,Y,thr)
 pair=(cKDTree(n).query(p)[0]<=50)
 return p,n,pair,s
def centers(name):
 angle=np.deg2rad(contacts[name][2]['HEADING_D'])
 yield 'target',0.,0.
 for k,az in [('along',angle),('across',angle+np.pi/2)]:
  for d in (-900,-600,600,900):yield k+str(d),d*np.sin(az),d*np.cos(az)
def counts():
 support=[];results=[]
 for i in range(4):
  r=raster(i)
  for name in contacts:
   c=crop(name,r)
   if c is None:continue
   z,ok,X,Y=c
   R=np.hypot(X,Y[:,None]);ind=np.unravel_index(np.argmin(R),R.shape)
   row=dict(name=name,platform=layers[i],primary=target(name)==i,center=int(z[ind]),nearest=round(R[ok].min(),1) if ok.any() else '',minimum=int(z.min()),maximum=int(z.max()))
   for rad in (100,250,500,1000):
    a=R<=rad
    row['decoded'+str(rad)]=round((z[a]>=0).mean(),4)
    row['support'+str(rad)]=round(ok[a].mean(),4)
   support.append(row)
   if row['support100']<.95 and row['support250']<.95:continue
   regions=[]
   for center,cx,cy in centers(name):
    dist=np.hypot(X-cx,Y[:,None]-cy)
    for rad in (100,250):
     area=dist<=rad
     if ok[area].mean()>=.95:regions.append((center,cx,cy,rad,ok[area].mean()))
   for thr in (2.5,3.,4.):
    p,n,pair,s=scores(z,ok,X,Y,thr)
    for center,cx,cy,rad,frac in regions:
     mask=lambda t:np.linalg.norm(t-[cx,cy],axis=1)<=rad
     results.append(dict(name=name,platform=layers[i],primary=target(name)==i,threshold=thr,center=center,radius=rad,display=round(frac,4),MADscale=round(s,2),bright=mask(p).sum(),dark=mask(n).sum(),paired=(mask(p)&pair).sum()))
 save('support',support);save('counts',results)
 out=[]
 for t in results:
  if t['center']!='target':continue
  ctrls=[v for v in results if all(t[k]==v[k] for k in ('name','platform','threshold','radius')) and v['center']!='target']
  u=dict(t,controls=len(ctrls))
  for key in ['bright','dark','paired']:
   a=[v[key] for v in ctrls]; u[key+'Med']=np.median(a) if a else '';u[key+'Max']=max(a,default='');u[key+'GE']=sum(v>=t[key] for v in a)
  out.append(u)
 save('results',out)
if __name__=='__main__':masks();counts()
