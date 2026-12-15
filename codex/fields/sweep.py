"""Exploratory local sweep, executed after atlas review. Candidate generation, no probabilities."""
from fields import *
from scipy.spatial import cKDTree
import itertools
def rectangles():
 r=raster(1)
 for group in [('FD0078','FD0146','FE0152'),('FS0056',),('FE0086',),('FD0289',),('FE0116',),('FD0301',),('FE0150',),('FE0194',),('FE0196',)]:
  bids=set(b for n,b,a,c in tiles(r) if n in group)
  js=[v%r.cols for v in bids];ks=[v//r.cols for v in bids]
  assert len(bids)==(max(js)-min(js)+1)*(max(ks)-min(ks)+1)
  data=np.vstack([np.hstack([np.load(f'tiles/1_{j+k*r.cols}.npy') for j in range(min(js),max(js)+1)]) for k in range(min(ks),max(ks)+1)])
  lon=r.left+(np.arange(data.shape[1])+min(js)*512+.5)*r.dx
  lat=r.top-(np.arange(data.shape[0])+min(ks)*512+.5)*r.dy
  dx=geo.inv(lon[0],lat.mean(),lon[0]+r.dx,lat.mean())[2]
  dy=geo.inv(lon[0],lat.mean(),lon[0],lat.mean()+r.dy)[2]
  X=np.arange(len(lon))*dx
  Y=-np.arange(len(lat))*dy
  yield group[0],data.astype(float),X,Y,lon,lat
def candidates(z,X,Y,thr):
 dx,dy=X[1],-Y[1]
 ok=z>0
 sig=[25/dy,25/dx]
 support=nd.gaussian_filter(ok.astype(float),sig)
 bg=nd.gaussian_filter(z*ok,sig)/np.maximum(support,1e-8)
 good=ok&(support>.95)
 a=(z-bg)[good];m=np.median(a);s=1.4826*np.median(np.abs(a-m))
 res=(z-bg-m)/s
 # Count any dark features in thresholded connected components.
 labs,k=nd.label((res<=-thr)&good,np.ones((3,3)))
 size=np.bincount(labs.ravel())
 ids=np.flatnonzero((size>=2)&(size<=24)&(np.arange(len(size))>0))
 ypos,xpos=np.array(nd.maximum_position(-res,labs,ids)).reshape(-1,2).T
 coords=np.column_stack([X[xpos],Y[ypos]])
 tree=cKDTree(coords);keep=np.ones(len(ids),bool)
 for i in np.argsort(res[ypos,xpos],kind='stable'):
  if keep[i]:keep[tree.query_ball_point(coords[i],20)]=False;keep[i]=True
 peak=coords[keep]
 # Require textured-display support and reject large patches (>=25 px threshold-excursions) near peak center.
 big=(size[labs]>=25)&(labs>0)
 y,x=np.mgrid[0:z.shape[0]:10,0:z.shape[1]:10]
 mask=(nd.distance_transform_edt(np.pad(good,1),sampling=(dy,dx))[1:-1,1:-1][y,x]>300)
 eligible=int(mask.sum())
 if big.any():mask&=nd.distance_transform_edt(~big,sampling=(dy,dx))[y,x]>150
 y,x=y[mask],x[mask]
 windows=np.column_stack([X[x],Y[y]])
 peakTree=cKDTree(peak)
 n=peakTree.query_ball_point(windows,100,return_length=True)
 m=peakTree.query_ball_point(windows,300,return_length=True)-n
 return x,y,n,m,peak,s,eligible
def scan():
 results=[];summary=[]
 for name,z,X,Y,lon,lat in rectangles():
  dx,dy=X[1],-Y[1]
  for threshold in [4.,5.]:
   x,y,n,m,peak,s,eligible=candidates(z,X,Y,threshold)
   # Separate top local maxima by at least 600 m and avoid archived centers by at least 500 m.
   prior=np.array([((a-lon[0])*dx/(lon[1]-lon[0]),(b-lat[0])*dy/(lat[0]-lat[1])) for a,b,_ in contacts.values()])
   dist=cKDTree(prior).query(np.column_stack([X[x],Y[y]]))[0]
   idx=np.flatnonzero(dist>=500);score=n-m/8
   selected=[];top=0
   for j in idx[np.lexsort((m[idx],-n[idx],-score[idx]))]:
    if n[j]<4:continue
    u,v=X[x[j]],Y[y[j]]
    if any(np.hypot(u-a,v-b)<600 for a,b in selected):continue
    selected.append((u,v));top+=1
    pts=peak[np.linalg.norm(peak-[u,v],axis=1)<=100]-[u,v]
    minor,major=np.linalg.eigvalsh(np.cov(pts.T))
    xx,yy=lon[x[j]],lat[y[j]];nm=nearest((xx,yy),Case())[0]
    results.append(dict(block=name,threshold=threshold,rank=top,lon=round(xx,7),lat=round(yy,7),nm=round(nm,2),peaks=n[j],ring=m[j],excess=score[j],axis_ratio=round(np.sqrt(minor/major),3),closestArchiveM=round(dist[j])))
    if top>=15:break
   summary.append(dict(block=name,threshold=threshold,cells=z.size,nonzeroKm2=round(np.count_nonzero(z)*dx*dy/1e6,3),mad=round(s,3),windows300=eligible,clear=len(n),outside500=len(idx),fourPlus=sum(n[idx]>=4),sixPlus=sum(n[idx]>=6)))
   print(summary[-1],flush=True)
 save('sweep',results);save('search',summary)
if __name__=='__main__':scan()
