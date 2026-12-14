from loc import *
import json,zlib,hashlib
from scipy.ndimage import distance_transform_edt as edt, binary_dilation, binary_erosion
from scipy.spatial import cKDTree
from functools import lru_cache
from concurrent.futures import ThreadPoolExecutor
sha=lambda x:hashlib.sha256(x).hexdigest()

class Raster:
 def __init__(self,key):
    self.key=key
    self.d=json.loads(Path('data/'+key+'.json').read_text())
    self.a,b,self.x,c,self.e,self.y=self.d['trans']
    assert b==c==0 and self.a>0 and self.e<0
    self.dt=np.dtype(self.d['dtype'])
    self.bytes=Path('data/'+key+'.blocks').read_bytes()
    self.nodata=self.d['nodata']
    for r,c,u,h in self.d['windows']:
        a=self.window(r,c,u)
        assert sha(a.tobytes())==h
 def index(self,x,y):
    return (np.floor((y-self.y)/self.e).astype(int),
            np.floor((x-self.x)/self.a).astype(int))
 def lonlat(self,r,c):
    return self.x+(c+.5)*self.a,self.y+(r+.5)*self.e
 @lru_cache(None)
 def block(self,r,c):
    k=f'{r},{c}'
    i,n,h,_=self.d['blocks'][k]
    v=self.bytes[i:i+n];assert sha(v)==h
    b=np.frombuffer(zlib.decompress(v),self.dt).reshape(512,512)
    return b
 def window(self,r,c,u):
    i,j=int(r-u),int(c-u)
    m,n=int(r+u),int(c+u)
    block=np.block([[self.block(y,x)for x in range(j//512,n//512+1)]for y in range(i//512,m//512+1)])
    return block[i%512:i%512+2*u+1,j%512:j%512+2*u+1]

def align(rs,idx,rad):
 g=rs[-1]
 i,j=g.d['windows'][idx][:2]
 r,c=np.ogrid[-rad:rad+1,-rad:rad+1]
 x,y=g.lonlat(i+r,j+c)
 ims=[]
 for s in rs:
    row,col=s.index(x,y)
    ii,jj,u,_=s.d['windows'][idx]
    rr,cc=row-ii+u,col-jj+u
    assert min(rr.min(),cc.min())>=0 and max(rr.max(),cc.max())<=2*u
    ims.append(s.window(ii,jj,u)[rr,cc])
 assert np.array_equal(ims[-1],g.window(i,j,rad))
 return ims,i,j
def summary(p,rs,models):
    idx,pts=p
    g=rs[-1]
    n=340
    ims,i,j=align(rs,idx,n)
    gp=ims[-1]
    dx=1000*dist(g.lonlat(i,j),g.lonlat(i,j+1));dy=1000*dist(g.lonlat(i,j),g.lonlat(i+1,j))
    area=dx*dy
    others=np.logical_or.reduce([(a>0)&(a!=256) for a in ims[:3]])
    blank=gp==0
    rel=np.argwhere(blank)
    conn,C=label(blank)
    counts=np.bincount(conn.ravel())
    large=np.where((counts>=300)&(np.arange(len(counts))!=0))[0]
    near=sorted((np.min(np.hypot((r-n)*dy,(c-n)*dx)),k)for k in large for r,c in [np.nonzero(conn==k)])
    assert near and near[0][0]<100
    mind,k=near[0]
    piece=conn==k
    rr,cc=np.nonzero(piece)
    assert not np.any(piece[[0,-1],:]) and not np.any(piece[:,[0,-1]])
    lat=g.lonlat(i+rr.mean()-n,j+cc.mean()-n)
    actual=C7 if idx==5 else models[32746](pts.mean(axis=0))
    dcent=dist(lat,actual)*1000
    def local(q):
        r,c=g.index(q[...,0],q[...,1])
        return r-i+n,c-j+n
    di=edt(piece,sampling=(dy,dx));do=edt(~piece,sampling=(dy,dx));ds=di-do
    mr,mc=local(np.array(actual));decoded=ds[mr,mc]
    edge=piece & ~binary_erosion(piece)
    close=np.array([np.hypot((r-mr)*dy,(c-mc)*dx) for r,c in np.argwhere(edge)])
    assert abs(close.min()-abs(decoded))<=8
    assert np.isclose(abs(ds[n,n]),cKDTree(np.argwhere(~piece if piece[n,n] else piece)*[dy,dx]).query([n*dy,n*dx])[0])
    fit=[]
    for name,fn in models.items():
        r,c=local(fn(pts.mean(axis=0)));fr,fc=local(fn(pts))
        fit.append([round(float(ds[r,c]),1),int(np.sum(piece[fr,fc]))])
    rng=np.random.default_rng(8741+idx)
    angles=rng.uniform(0,2*np.pi,4096)
    radius=np.sqrt(rng.uniform(300**2,1300**2,4096))
    u,v=np.rint(n+radius*np.cos(angles)/dy).astype(int),np.rint(n+radius*np.sin(angles)/dx).astype(int)
    eligible=(counts[conn]>=300)&(conn>0)
    nearblank=edt(~eligible,sampling=(dy,dx))
    # Nearby hits include the paired site and unrelated blanks
    bg=[int(np.sum(nearblank[u,v]<=r))for r in (0,110,220)]
    holes=[]
    for _,l in near:
        yy,xx=np.nonzero(conn==l)
        if min(xx.min(),yy.min())<1 or max(xx.max(),yy.max())==2*n:continue
        y0,x0=yy.mean(),xx.mean()
        for fn in [models[32746]]:
            q=g.lonlat(i+y0-n,j+x0-n)
            d=min(dist(q,a)for a in targets)*1000
            if d>300:holes.append((round(d),len(xx)))
    dilated=binary_dilation(piece)
    filled=piece&~others
    sensitive=label(blank,np.ones((3,3),int))[0]
    area8=int(np.sum(sensitive==sensitive[rr[0],cc[0]]))
    return dict(id=idx,magenta_pixels=len(pts),native=int(piece.sum()),area_ha=round(piece.sum()*area/10000,3),
        magenta_ha=round(len(pts)*109.2**2/10000,3),native8=area8,
        distance_to_300px_blank_m=round(float(mind),1),centroid_deg=np.array(lat).round(7).tolist(),
        distance_to_native_centroid_m=round(float(dcent),1),signed_clearance_m=round(float(decoded),1),
        width_height_m=[round((np.ptp(cc)+1)*dx),round((np.ptp(rr)+1)*dy)],
        other_nonzero=[int(np.sum((a[piece]>0)&(a[piece]!=256)))for a in ims[:3]],
        non_nodata_DHJ=int(np.sum(ims[2][piece]!=256)),models=fit,random_hits=bg,
        unmatched=holes,nominal_q_samples=[int(a[mr,mc])for a in ims],
        min_nonzero=int(np.min(gp[dilated&~piece])),nonzero_ring=int(np.sum((gp>0)&dilated)),
        eroded_cells=int(binary_erosion(filled).sum()))
def build():
 global targets
 models={m:register(m)for m in (32746,32747,'bilinear')}
 points=centers()
 targets=[models[32746](p.mean(axis=0))for p in points]
 rs=[Raster(k)for k in ('tiles0','tiles1','tiles2','gp')]
 with ThreadPoolExecutor(3) as ex:
    out=list(ex.map(lambda p:summary(p,rs,models),enumerate(points)))
 for tol in [90,30]:
    print('tol',tol,[(len(p),round(min(dist(models[32746](p.mean(axis=0)),t)for t in targets)*1000))for p in centers(tol) if min(dist(models[32746](p.mean(axis=0)),t)for t in targets)<1])
 print(json.dumps(out,indent=2))
if __name__=='__main__':build()
