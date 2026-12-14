from geom import *
from pathlib import Path
import re,io
import numpy as np
from pyproj import Transformer
sites={"C7":(94.8547292,-33.4148418)}
from PIL import Image
def frame(n):
 s=Path('data/review.pdf').read_bytes();assert s.startswith(b'%PDF')
 j=list(re.finditer(b'\xff\xd8\xff',s))[n].start()
 return np.asarray(Image.open(io.BytesIO(s[j:s.index(b'\xff\xd9',j)+2]))).astype(float)
from scipy.optimize import least_squares,root
from scipy.ndimage import label
C7=sites['C7']
center=(95.3,-33.177)
def graticule():
    data=[]
    for y,xs in [(17.5,[29,244,458,672,887,1101.5,1316]),(946,[34,246,458.5,671,883,1095,1308])]:
        data.extend((x,y,0,94.25+i*.25)for i,x in enumerate(xs))
    for x,ys in [(27,[272,525.5,779]),(1370.5,[274,528,783])]:
        data.extend((x,y,1,-33-i*.25)for i,y in enumerate(ys))
    return data
def reg(n):
 dat=graticule();pix=np.array([p[:2]for p in dat]);which=np.array([p[2]for p in dat])
 target=np.array([p[3]for p in dat]);k=np.arange(len(dat));km=np.array([93,111])[which]
 for model in [32746,32747,'affine','bilinear']:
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
    def pred(q,mat=M):return root(lambda p:ll(p,mat)-q,[600,600]).x
    hold=[fit(k!=i)for i in k]
    errs=np.array([residual(m)[i]for i,m in enumerate(hold)])
    p=pred(C7)
    shift=max(dist(C7,ll(p,m))for m in hold)
    print(model,'rms, max, C7 holdout shift km',np.round([np.mean(errs**2)**.5,np.max(abs(errs)),shift],4),
        'C7, center',p.round(2),pred(center).round(2))
    im=frame(n)
    r,g,b=im.transpose(2,0,1)
    v,u=np.nonzero(np.minimum(r,b)-g>=60)
    print('distance to nearest magenta center px',round(float(np.hypot(u-p[0],v-p[1]).min()),3))
    print('offset to red dot km',round(np.linalg.norm(pred(center)-[928,451])*.1092,3))
    if model==32746:
      pos,origin=p,pred(center)
      converter=lambda z,iv=inv,coef=M.copy():np.array(iv.transform(*(np.column_stack([(z[:,0]-700)/700,(z[:,1]-500)/500,np.ones(len(z))])@coef*1000).T)).T
 im=frame(n)
 scale=dist(C7,converter(np.array([pos+[1,0]]))[0])
 print('km per px',round(scale,4),'scale bar 30 km',round(scale*(1268-995),3))
 assert abs(scale*(1268-995)-30)<.3
 x,y=np.rint(pos).astype(int)
 print('RGB',im[y,x])
 red,green,blue=im.transpose(2,0,1)
 for tol in [30,60,90]:
    mask=np.minimum(red,blue)-green>=tol
    ys,xs=np.nonzero(mask)
    proj=converter(np.stack([xs,ys],axis=1))
    d=np.array([dist(C7,m) for m in proj]);i=np.argmin(d)
    print(tol,'nearest km',round(d[i],4),'px',xs[i],ys[i],'lon,lat',proj[i].round(6),'count <=1km',int((d<=1).sum()))
    # perturb registration by up to 1.5 pixels in either direction
    irr=np.random.default_rng(1299)
    from scipy.spatial import cKDTree
    tree=cKDTree(np.stack([xs,ys],axis=1))
    rr=tree.query(pos+irr.uniform(-1.5,1.5,(4096,2)))[0]
    print('jitter at <= 1 px, 3px',int(np.sum(rr<=1)),int(np.sum(rr<=3)))
    assert len(rr)==4096 and np.max(rr)<=3
    controls=irr.uniform((220,240),(1160,860),(4096,2))
    dd=tree.query(controls)[0]
    print('uniform viewport control hits 1px, 3px',int(np.sum(dd<=1)),int(np.sum(dd<=3)))
    assert ((dd<=3).sum()<12)==(tol!=30)
    labels,N=label(mask,np.ones((3,3),int))
    for cc in np.unique(labels[ys[d<3],xs[d<3]]):
        ids=np.where(labels[ys,xs]==cc)[0]
        print('blob',len(ids),np.mean(proj[ids],axis=0).round(6),'center km',round(dist(C7,proj[ids].mean(axis=0)),3))
 ys,xs=np.nonzero((red>green+25)&(red>blue+15))
 rr=np.hypot(xs-origin[0],ys-origin[1])*scale
 for ring in (0,5,10,20,40):
    values=rr[np.abs(rr-ring*1.852)<(2.5 if ring else 1.2)]
    assert len(values)>20
    print('ring',ring,len(values),round(float(np.median(values)),4))
    if ring in [10,20,40]:assert .97<np.median(values)/(ring*1.852)<.99
 print('dot estimated',np.array([xs[rr<1.2].mean(),ys[rr<1.2].mean()]).round(2))
def controls():
 rng=np.random.default_rng(51206)
 fg=rng.integers([180,0,160],[255,55,245],(5000,3))
 bg=fg[:,[1,0,2]]
 for yes,(a,b,c) in zip([True,False],[fg.T,bg.T]):
    m=np.minimum(a,c)-b
    assert np.all(m>90) if yes else np.all(m<0)
 print('magenta synthetic 5000 positive, 5000 scrambled')
if __name__=='__main__':controls();reg(5)
