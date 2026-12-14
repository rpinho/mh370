from study import *
from scipy.ndimage import find_objects
def summary(k,m,pts,rs):
    gp=rs[-1]
    imgs,i,j=align(rs,k,340)
    a=imgs[-1];n=340
    dx=1000*dist(gp.lonlat(i,j),gp.lonlat(i,j+1))
    dy=1000*dist(gp.lonlat(i,j),gp.lonlat(i+1,j))
    cells=dx*dy
    row,col=np.ogrid[-n:n+1,-n:n+1]
    Y,X=np.ogrid[:2*n+1,:2*n+1]
    def blob(mask):
        ids,N=label(mask)
        sizes=np.bincount(ids.ravel());sizes[0]=0
        yy,xx=np.nonzero(sizes[ids]>=300)
        l=np.argmin(np.hypot((yy-n)*dy,(xx-n)*dx))
        return ids==ids[yy[l],xx[l]]
    hit=blob(a==0); rr,cc=np.nonzero(hit)
    def pca(xy,s):
        w,vec=np.linalg.eigh(np.cov(xy.T))
        angle=np.degrees(np.arctan2(*vec[:,-1]))%180
        return np.round([angle,*((np.ptp(xy@vec,axis=0)+s)[::-1])],1)
    native=pca(np.column_stack((cc*dx,-rr*dy)),5)
    mapped=pca(pts*np.array([109.2,-109.2]),109.2)
    print(k,'native and mark [deg E of N, long, short]',native,mapped,'cells at cutoffs 0,1,5,10',[int(blob(a<=l).sum())for l in (0,1,5,10)])
    # Supersample map pixel squares onto native cells by inverting the local affine Jacobian.
    xy=m(pts.mean(axis=0)); r0,c0=gp.index(*xy)
    def meter(p):
        lon,lat=m(p);return np.array([(lon-gp.x)/gp.a-.5-j+n,(lat-gp.y)/gp.e-.5-i+n])
    start=pts.mean(axis=0)
    t=meter(start)
    J=np.stack((meter(start+[1,0])-t,meter(start+[0,1])-t),axis=1)
    inv=np.linalg.inv(J)
    xx=inv[0,0]*(X-t[0])+inv[0,1]*(Y-t[1])+start[0]
    yy=inv[1,0]*(X-t[0])+inv[1,1]*(Y-t[1])+start[1]
    z=np.zeros((976,1381),bool);z[pts[:,1],pts[:,0]]=1
    region=z[np.rint(yy).astype(int),np.rint(xx).astype(int)]
    def overlap(r):
        inter=np.sum(hit&r)
        return round(float(inter/np.sum(hit|r)),3)
    print('mark/native coverage, IoU and 1,2 px cardinal shifts max/min',
          np.round([(region&hit).sum()/region.sum(),(region&hit).sum()/hit.sum(),overlap(region)],3),
          [[min(ar),max(ar)]for d in [22,44] for ar in [[overlap(np.roll(region,a,b))for a in (d,-d)for b in (0,1)]]])
    for arr in (imgs[0],imgs[1],imgs[2]):
        assert np.all(np.isin(arr[hit],[0,256]))
    # Coupled fragment controls. Unmatched means no accepted symbol center nearby.
    ids,N=label(a==0)
    sizes=np.bincount(ids.ravel());sizes[0]=0
    for v in np.where(sizes>=300)[0]:
        R,C=np.nonzero(ids==v)
        if min(R.min(),C.min())<1 or max(R.max(),C.max())>=2*n:continue
        l=gp.lonlat(i+R.mean()-n,j+C.mean()-n)
        d=min(dist(l,m(p.mean(axis=0)))for p in ptsall)*1000
        if d>300:
            fg=np.logical_or.reduce([(arr>0)&(arr!=256) for arr in imgs[:3]])
            print('unmatched',np.array(l).round(7),round(d),len(R),int(fg[R,C].sum()))
if __name__=='__main__':
 rs=[Raster(k)for k in ('tiles0','tiles1','tiles2','gp')]
 ptsall=centers()
 m=register(32746)
 for i,p in enumerate(ptsall):summary(i,m,p,rs)
