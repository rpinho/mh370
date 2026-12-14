from original import *
def register(model):
 dat=graticule();pix=np.array([p[:2]for p in dat]);which=np.array([p[2]for p in dat])
 target=np.array([p[3]for p in dat]);k=np.arange(len(dat));km=np.array([93,111])[which]
 def basis(xy):
    a,b=(xy[...,0]-700)/700,(xy[...,1]-500)/500
    return np.stack([a,b,np.ones_like(a)]+([a*b] if model=='bilinear' else []),axis=-1)
 T=basis(pix)
 lon=95+(pix[:,0]-671)/850;lat=-33-(pix[:,1]-273)/1014
 if isinstance(model,int):
    tr=Transformer.from_crs(4326,model,always_xy=True)
    inv=Transformer.from_crs(model,4326,always_xy=True)
    uv=np.array(tr.transform(lon,lat)).T/1000
    def ll(xy,coef):return np.array(inv.transform(*(basis(xy)@coef*1000).T)).T
 else:
    uv=np.stack((lon,lat),axis=-1)
    def ll(xy,coef):return basis(xy)@coef
 init=np.linalg.lstsq(T,uv,rcond=None)[0]
 def residual(coef):return (ll(pix,coef)[k,which]-target)*km
 def fit(ind):return least_squares(lambda c:residual(c.reshape(init.shape))[ind],init.ravel()).x.reshape(init.shape)
 M=fit(k)
 return lambda xy:ll(np.array(xy),M)
def centers(tol=60):
 im=frame(5);r,g,b=im.transpose(2,0,1)
 mask=np.minimum(r,b)-g>=tol
 mask[:430,:300]=False
 ids,N=label(mask,np.ones((3,3),int))
 pts=[]
 for cc in np.where(np.bincount(ids.ravel())[1:]>=3)[0]+1:
    y,x=np.nonzero(ids==cc)
    pts.append(np.column_stack((x,y)))
 return pts
if __name__=='__main__':
 model=register(32746)
 for tol in [60,90]:
    for i,pts in enumerate(centers(tol)):
        q=model(pts.mean(axis=0))
        print(tol,i,len(pts),pts.mean(axis=0).round(1),q.round(6),round(dist(q,C7),3))
