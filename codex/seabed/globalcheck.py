"""Sample entire v1.2 core at 100 m in LAEA, measuring to exposed official ~40m sonar pixels and reconstructed OI."""
from compare import *
from scipy.ndimage import binary_erosion
from scipy.spatial import cKDTree
def project():
 return pyproj.Transformer.from_crs(4326,'+proj=laea +lat_0=-35.5 +lon_0=91.5 +datum=WGS84 +units=m',always_xy=True)
def seeds(t):
 X,Y=np.meshgrid(np.arange(8802,9600,4)/100,np.arange(-3902,-3199,4)/100)
 top=[g for k,g in shp('posterior_runs') if k=='top']
 core=next(g for k,g in shp('posterior_runs') if k=='core')
 n=sum(s.contains_xy(g,X,Y).astype(int) for g in top)
 assert np.array_equal(n>=12,s.contains_xy(core,X,Y))
 X,Y,n=X[n>=12],Y[n>=12],n[n>=12]
 u,v=np.meshgrid(np.arange(36)/900+.5/900-.02,np.arange(44)/1100+.5/1100-.02)
 lon=(X[:,None]+u.flatten()).ravel();lat=(Y[:,None]+v.flatten()).ravel()
 x,y=t.transform(lon,lat)
 votes=np.repeat(n,u.size)
 return lon,lat,np.column_stack((x,y)),votes
def query(t,lon,lat,points,i):
 r=Raster(i,3)
 # crop by bounding rectangle with a minimum 22 km margin
 left,top=r.xy(lon.min()-.35,lat.max()+.25)
 right,bottom=r.xy(lon.max()+.35,lat.min()-.25)
 a,b=max(0,left//512),max(0,top//512)
 c,d=min(r.cols,1+right//512),min((r.h+511)//512,1+bottom//512)
 img=np.vstack([np.hstack([valid(r.block(k*r.cols+j),i) for j in range(a,c)]) for k in range(b,d)])
 k,j=np.nonzero(img & ~binary_erosion(img,structure=np.ones((3,3))))
 x,y=t.transform(r.left+(j+512*a+.5)*r.dx,r.top-(k+512*b+.5)*r.dy)
 tree=cKDTree(np.column_stack((x,y)))
 dist=tree.query(points,distance_upper_bound=20000,workers=2)[0]/1000
 dist[valid(r.sample(lon,lat),i)]=0
 print(i,np.sum(dist==0),len(j),flush=True)
 return dist
def find():
 t=project()
 lon,lat,p,n=seeds(t)
 print('samples',len(lon),flush=True)
 geo=np.minimum.reduce([query(t,lon,lat,p,i) for i in range(4)])
 oi=[s.transform(g,t.transform,interleaved=False) for k,g in shp('oi_coverage') if k=='oi2018' or k.startswith('oi2025p')]
 later=np.zeros(len(lon))
 keep=geo>0
 later[keep]=s.distance(s.points(p[keep]),s.union_all(oi))/1000
 np.savez('dist.npz',lon=lon,lat=lat,p=p,n=n,geo=geo,later=later)
def summarize(source='dist.npz',dest='global.csv'):
 with np.load(source) as f:
  lon,lat,p,n,geo,later=[f[k] for k in ('lon','lat','p','n','geo','later')]
 rows=[]
 for extension in (0,2,5,10):
  gap=np.minimum(geo,np.maximum(later-extension,0))
  val=gap.copy()
  for j in range(10):
   i=np.argmax(val)
   if val[i]<.5: break
   rows.append(dict(oi_extra_km=extension,rank=j+1,lon=round(lon[i],5),lat=round(lat[i],5),votes=n[i],ga_km=round(geo[i],3),oi_km=round(later[i],3),gap_km=round(val[i],3)))
   val[np.sum((p-p[i])**2,axis=1)<20000**2]=0
 with open(dest,'w') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
if __name__=='__main__':find();summarize()
