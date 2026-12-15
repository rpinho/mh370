"""Fixed Deep Tow screen. No AUV values used to screen or order candidates."""
from terrain import *
from scipy import ndimage as nd
from concurrent.futures import ThreadPoolExecutor
from time import monotonic
def strip(i,lon,lat,N,control=False):
 r=raster(i);j,k=r.xy(lon,lat)
 xx=np.arange(j-N,j+N+1);yy=np.arange(k-N,k+N+1)
 x=(r.left+(xx+.5)*r.dx-lon);y=(r.top-(yy+.5)*r.dy-lat)
 sx,sy=scale(lon,lat,r);x*=sx;y*=sy
 output=np.full((len(y),len(x)),-1,dtype=np.int16)
 for u in np.unique(xx//512):
  for v in np.unique(yy//512):
   b=int(u+v*r.cols);p=tile(i,b)
   if control:p=root/'fields'/p
   if not p.exists():continue
   a=np.load(p);iy,ix=yy//512==v,xx//512==u
   output[np.ix_(iy,ix)]=a[np.ix_(yy[iy]%512,xx[ix]%512)]
 return output.astype(float),x,y
def getblock(b,lon,lat):
 if type(b)==str:return strip(1,lon,lat,256,True)
 r=raster(1);sx,sy=scale(lon,lat,r)
 X=(np.arange(512)-255.5)*r.dx*sx
 Y=(255.5-np.arange(512))*r.dy*sy
 return np.load(tile(1,b)).astype(float),X,Y
def terrain(m,C):
 X,Y=m[:2];Z=m[2:];x,y=np.meshgrid(X,Y)
 tree=cKDTree(np.column_stack((x.ravel(),y.ravel())))
 # Smallest possible center spacing exceeds 119 m, so 36 samples more than cover a 300 m disk.
 dist,ids=tree.query(C,k=36)
 assert (dist[:,-1]>300).all()
 inside=dist<=300
 h=Z.ravel()[ids]
 n=inside.sum(axis=1)
 valid=np.all(np.isfinite(h)|~inside,axis=1)&(n>=15)
 dh=np.where(inside,h,-np.inf).max(axis=1)-np.where(inside,h,np.inf).min(axis=1)
 return n,valid,dh
def signal(z,X,Y):
 ok=z>0;sig=25/(Y[0]-Y[1]),25/(X[1]-X[0])
 support=nd.gaussian_filter(ok.astype(float),sig)
 bg=nd.gaussian_filter(z*ok,sig)/np.maximum(1e-8,support)
 good=(support>.95)&ok
 val=(bg-z)[good]
 if not len(val):return None,None,0
 mid=np.median(val);s=1.4826*np.median(abs(val-mid))
 if not s:return None,None,0
 return (bg-z-mid)/s,good,s
def patches(resid,good,X,Y,th):
 if resid is None:return np.zeros((0,2))
 labels,k=nd.label((resid>=th)&good,np.ones((3,3)))
 sizes=np.bincount(labels.ravel());ids=np.flatnonzero((sizes>=2)&(sizes<=50)&(np.arange(len(sizes))>0))
 if not len(ids):return np.zeros((0,2))
 pos=np.array(nd.maximum_position(resid,labels,ids)).reshape(-1,2)
 y,x=pos.T;xy=np.column_stack((X[x],Y[y]))
 tree=cKDTree(xy);keep=np.ones(len(xy),bool)
 for k in np.argsort(-resid[y,x],kind='stable'):
  if keep[k]:keep[tree.query_ball_point(xy[k],20)]=False;keep[k]=True
 return xy[keep]
def line_data():
 alpha=np.deg2rad(np.arange(0,180,2))[:,None,None]
 t=np.arange(-260.,261.,5.);t=t[np.abs(t)>=110][None,None,:]
 q=np.arange(-120.,121.,5.)[None,:,None]
 return q*np.cos(alpha)+t*np.sin(alpha),-q*np.sin(alpha)+t*np.cos(alpha)
LX,LY=line_data()
def seam(z,X,Y,u,v):
 xx=(LX+u-X[0])/(X[1]-X[0]);yy=(LY+v-Y[0])/(Y[1]-Y[0])
 vals=nd.map_coordinates(z,[yy,xx],order=1)
 jumps=abs(np.median(vals[:,2:,:]-vals[:,:-2,:],axis=2))
 k,j=np.unravel_index(np.argmax(jumps),jumps.shape)
 return int(k*2),int(-115+j*5),float(jumps[k,j])
def outside(p,a,q):
 t=np.deg2rad(a)
 return abs(p[:,0]*np.cos(t)-p[:,1]*np.sin(t)-q)>30
def analyze(item):
 b,lon,lat,m=item
 z,X,Y=getblock(b,lon,lat)
 control=type(b)==str
 if control:
  C=np.array([[0.,0.]]);iy=ix=np.array([256]);support=np.array([(z[np.hypot(X,Y[:,None])<=300]>0).all()])
 else:
  ix,iy=np.meshgrid(np.arange(64,449,8),np.arange(64,449,8));ix=ix.ravel();iy=iy.ravel()
  C=np.column_stack((X[ix],Y[iy]))
  support=nd.distance_transform_edt(np.pad(z>0,1),sampling=(Y[0]-Y[1],X[1]-X[0]))[iy+1,ix+1]>300
 n,valid,dh=terrain(m,C)
 terrain_ok=support&valid;eligible=terrain_ok&(dh<=10)
 summ=dict(block=b,centers=len(C),positive=int((z>0).sum()),support=int(support.sum()),terrain=int(terrain_ok.sum()),flat=int(eligible.sum()),mad='',n5=0,n4=0,pass5=0,pass4=0)
 if not control and not eligible.any():return summ,[]
 res,good,s=signal(z,X,Y);summ['mad']=round(s,4)
 pp={t:patches(res,good,X,Y,t) for t in [5,4]}
 count={t:cKDTree(p).query_ball_point(C,100,return_length=True) for t,p in pp.items()}
 selected=np.flatnonzero(eligible&((count[4]>=5)|(count[5]>=5)))
 if control:selected=[0]
 sx,sy=scale(lon,lat,raster(1));out=[]
 for j in selected:
  u,v=C[j];a,q,g=seam(z,X,Y,u,v)
  row=dict(block=b,row=iy[j],col=ix[j],lon=round(lon+u/sx,8),lat=round(lat+v/sy,8),samples=n[j],relief=round(dh[j],3),flat=int(eligible[j]),az=a,offset=q,jump=round(g,2))
  for t in [5,4]:
   p=pp[t]-C[j];p=p[np.linalg.norm(p,axis=1)<=100]
   free=int(outside(p,a,q).sum());k=len(p)
   ok=bool(eligible[j] and k>=5 and free>=3)
   row.update({f'dark{t}':k,f'free{t}':free,f'pass{t}':int(ok)})
   summ[f'n{t}']+=int(eligible[j] and k>=5);summ[f'pass{t}']+=int(ok)
  out.append(row)
 return summ,out
def suppress(rows,t):
 # All primary DT blocks are disjoint, with a >600 m gap between eligible centers on adjacent tiles.
 kept=[]
 for row in sorted(rows,key=lambda r:(-r[f'free{t}'],-r[f'dark{t}'],r['relief'],r['block'],r['row'],r['col'])):
  if not row[f'pass{t}']:continue
  if all(geo.inv(row['lon'],row['lat'],a['lon'],a['lat'])[2]>=300 for a in kept):kept.append(row)
 return kept
def run():
 sites0=sites();items=[];stats=[];observed=[];refs=[];start=monotonic()
 raster(0);raster(1)
 with np.load('relief.npz') as ds:
  for b,(x,y) in sites0.items():
   if isinstance(b,int) and not tile(1,b).exists():continue
   items.append((b,x,y,ds[str(b)]))
 with ThreadPoolExecutor(max_workers=3) as pool:
  for j,(s,o) in enumerate(pool.map(analyze,items)):
   if type(s['block'])==str:refs.extend(o);continue
   stats.append(s);observed.extend(o)
   if j%50==0:print(j,len(items),len(observed),round(monotonic()-start,1),flush=True)
 save('stats',stats);save('controls',refs);save('fields',observed,list(refs[0]))
 for t in [4,5]:save('passed'+str(t),suppress(observed,t),list(refs[0]))
if __name__=='__main__':run()
