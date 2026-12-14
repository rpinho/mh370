from PIL import Image
from pathlib import Path
import numpy as np, io,re
from report import Q,dist,xy,G
controls={
 'u10':[(133,22),(334,24),(537,28),(136,262),None,(531,265),(137,500),(330,499),(524,502)],
 'u18':[(101,17),(253,19),(404,21),(103,193),None,(399,195),(105,365),(250,364),(393,366)]}
geo=[(x,y)for y in [-32,-34,-36]for x in [92,94,96]]
def image(k):
 s=Path('data/'+k+'.pdf').read_bytes()
 start=[m.start() for m in re.finditer(b'\xff\xd8\xff',s)][2 if k=='u10'else 1]
 im=Image.open(io.BytesIO(s[start:s.index(b'\xff\xd9',start)+2]))
 return np.asarray(im).astype(float)
def guess(k):
 a=image(k).mean(axis=2)
 matches=[]
 for q,p in zip(geo,controls[k]):
    if p is None:continue
    x,y=p
    box=a[y-6:y+7,x-6:x+7]
    tpl=np.zeros((7,7));tpl[3,:]=1;tpl[:,3]=1;tpl=tpl/tpl.sum()-1/49
    score=np.einsum('ijxy,xy->ij',np.lib.stride_tricks.sliding_window_view(box,(7,7)),tpl)
    yi,xi=np.unravel_index(score.argmin(),score.shape)
    print(q,x+xi-3,y+yi-3,round(score.min(),1))
    matches.append((x+xi-3,y+yi-3))
 return matches
def fit():
 from pyproj import Transformer
 from scipy.ndimage import distance_transform_edt
 utm=Transformer.from_crs(4326,32746,always_xy=True)
 def basis(q,kind):
    a,b=q[0]-94,q[1]+34
    if kind=='quadratic':return [a,b,1,a*b,a*a,b*b]
    if kind=='bilinear':return [a,b,1,a*b]
    if kind=='affine':return [a,b,1]
    u,v=utm.transform(*q)
    return [u/1e5,v/1e5,1]
 for k,pts in [('u10',[(133,23),(335,23),(537,27),(135,261),(530,266),(138,499),(330,499),(524,503)]),
               ('u18',[(101,18),(253,18),(404,20),(103,191),(399,194),(105,364),(249,364),(394,367)])]:
    assert guess(k)==pts
    img=image(k);Y=np.array(pts)
    latlon=[q for q in geo if q!=(94,-34)]
    scales=[dist(latlon[0],latlon[2])/np.linalg.norm(Y[0]-Y[2]),dist(latlon[0],latlon[5])/np.linalg.norm(Y[0]-Y[5])]
    scale=np.mean(scales)
    green=np.linalg.norm(img-[168,206,194],axis=2)
    print(k,'km/pixel',np.round(scales,3))
    for kind in ['utm','quadratic','bilinear','affine']:
        X=np.array([basis(q,kind)for q in latlon])
        def pos(ii):
           b=np.linalg.lstsq(X[ii],Y[ii],rcond=None)[0]
           return b
        full=pos(np.arange(8))
        hold=[pos(np.arange(8)!=i)for i in range(8)]
        residuals=np.array([np.linalg.norm(X[i]@hold[i]-Y[i])for i in range(8)])*scale
        px=basis(Q,kind)@full
        x,y=np.rint(px).astype(int)
        e=np.max([np.linalg.norm(basis(Q,kind)@m-px)for m in hold])*scale
        distances=[]
        for tolerance in [20,45,75]:
            isin=green<=tolerance
            dd=distance_transform_edt(isin)-distance_transform_edt(~isin)
            distances.append(round(float(dd[y,x]*scale),2))
        print(kind,'loo km rms,max,shift',np.round([np.mean(residuals**2)**.5,residuals.max(),e],3),
              'pix',np.round(px,2),'rgb',img[y,x].astype(int),'nearest opposite shade',distances)

        if kind=='utm':
            from scipy.ndimage import binary_closing
            # Distinguish nearest change of tone (ink) from unambiguous map water.
            sat=img[:,:,2]-img[:,:,0]
            print('B-R over 45,60,75 distance km',
                [round(float(distance_transform_edt(sat<=t)[y,x]*scale),2) for t in [45,60,75]])
            print('RGB NW, site, SE every 2px',[img[y+i,x+i].astype(int).tolist() for i in range(-6,7,2)])
            closed=[]
            for n in [0,1,2,3]:
                mask=green<=45
                if n:mask=binary_closing(mask,iterations=n)
                signed=distance_transform_edt(mask)-distance_transform_edt(~mask)
                closed.append(round(float(signed[y,x]*scale),2))
                # Outside boundary and interior sanity checks off the printed lines.
                assert signed[y-7,x-7]>=2 and signed[y+7,x+7]<-2
            print('apparent inside distances at 0-3 px closing',closed)
            assert abs(distances[1])<1.5
            assert np.linalg.det(full[:2])<0
            assert np.max(residuals)<1.25 and e<.16
            # 4096 perturbed synthetic positive / negative predictions.
            # Shift graticule centers by up to a pixel independently in both axes.
            # Check with 4096 row-scramble nulls, separated by a grid interval.
            rng=np.random.default_rng(230708)
            Ys=Y[None,:,:]+rng.uniform(-1,1,(4096,8,2))
            coef=np.linalg.pinv(X)@Ys
            def pred(pt,coef):return np.einsum('i,nij->nj',pt,coef)
            pxs=pred(basis(Q,kind),coef)
            assert np.max(np.linalg.norm(pxs-px,axis=-1))<1.42
            def hits(p):
                x1,y1=np.rint(p).astype(int).T
                return np.count_nonzero(green[y1,x1]<=45)
            assert hits(pxs-7)==4096 and hits(pxs+7)==0
            err=np.linalg.norm(X@coef-Ys,axis=2)
            assert np.max(np.sqrt(np.mean(err**2,axis=1)))<2
            scramble=np.roll(Ys,1,axis=1)
            wrong=np.linalg.pinv(X)@scramble
            err=np.linalg.norm(X@wrong-scramble,axis=2)
            assert np.min(np.sqrt(np.mean(err**2,axis=1)))>30
            print('jitter 4096x2 recovered, 4096 cyclic controls rejected, target passes RGB45',hits(pxs))
if __name__=='__main__':fit()
