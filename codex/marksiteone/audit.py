"""Independent registration of MH370 Site 1 progress maps. Coordinates here are lon, lat."""
from pathlib import Path
import hashlib
import numpy as np
import pymupdf
from PIL import Image
from scipy.spatial import cKDTree
from scipy.ndimage import binary_closing,generate_binary_structure,iterate_structure
from pyproj import Transformer

def image(file,ref):
    with pymupdf.open(file) as d:
        assert ref in [x[0] for x in d[1].get_images()]
        pix = pymupdf.Pixmap(d,ref)
        return np.frombuffer(pix.samples,np.uint8).reshape(pix.height,pix.width,3).astype(float)
def gcp():
    return np.array([[x,y] for y in [-32,-34,-36] for x in [92,94,96]])
def gridcoords(grid):
    tr=Transformer.from_crs(4326,32746,always_xy=True)
    x,y=tr.transform(*grid.reshape(-1,2).T)
    return (np.c_[x,y]-[500000,6200000])/1000
def models(grid,model='UTM46S'):
    if model=='UTM46S':
        x,y=gridcoords(grid).T
        return np.c_[x,y,1+0*x]
    x,y=(grid.reshape(-1,2)-[94,-34]).T
    if model=='quadratic':return np.c_[x,y,1+0*x,x*x,y*y,x*y]
    if model=='affine':return np.c_[x,y,1+0*x]
    raise ValueError
def fit(coords,p,model):
    mx=models(coords,model)
    cf=np.linalg.lstsq(mx,p,rcond=None)[0]
    loo=(mx@cf-p)/(1-np.diag(mx@np.linalg.pinv(mx)))[:,None]
    return cf,np.linalg.norm(mx@cf-p,axis=1),np.linalg.norm(loo,axis=1)
def dense_blocks(grid,n=121):
    # Approximate outer half cell by linear extrapolation. Evaluate a bilinear patch per quadrant.
    t=np.arange(n)*5/(n-1)-.5
    i,j=np.meshgrid(t,t,indexing='ij')
    a,b=np.clip(i.astype(int),0,3),np.clip(j.astype(int),0,3)
    da,db=(i-a)[...,None],(j-b)[...,None]
    return ((1-da)*((1-db)*grid[:,a,b]+db*grid[:,a,b+1])+da*((1-db)*grid[:,a+1,b]+db*grid[:,a+1,b+1]))
refs={10:[[133,23],[335,23],[537,27],[135,261],[333,261],[530,266],[138,499],[330,499],[524,503]],18:[[101,17],[253,17],[404,20],[103,190],[251,191],[399,194],[105,364],[249,364],[394,367]]}
def fit_atsb(geo,figure=53):
    x_ticks=np.arange(86,99,2)
    y_ticks=-np.arange(32,41,2)
    xs=np.arange(59.5,780,120)
    ys=np.array([98.5,241.,387.5,536.5,690.5])
    if figure==65:
        xs=np.array([110.,230.,349.5,470.,589.5,710.,829.5])
        ys=np.array([109.,251.5,398.,547.5,701.])
    a,b=np.polyfit(x_ticks,xs,1)
    def merc(lat):return np.arcsinh(np.tan(np.radians(lat)))
    c,d=np.polyfit(merc(y_ticks),ys,1)
    print('ATSB tick residuals',np.round(merc(y_ticks)*c+d-ys,2))
    lon,lat=geo.reshape(-1,2).T
    return np.c_[lon*a+b,merc(lat)*c+d]
def readmap(i):
    im=image(f'u{i}.pdf',36 if i==10 else 30)
    legend=image(f'u{i}.pdf',35 if i==10 else 33)
    rgb=np.median(legend[40:52,8:50],axis=(0,1))
    return im,np.linalg.norm(im-rgb,axis=-1),rgb
def stats(d,shape):
    z=d.reshape((2,-1))
    print(shape, 'km center / min / max',np.round(np.stack([z[:,z.shape[1]//2],z.min(1),z.max(1)]),2),'n<=0,1,2,3,5 km',[np.sum(z<=q,axis=1).tolist() for q in [0,1,2,3,5]])
def run():
    np.set_printoptions(precision=2,suppress=True)
    g=np.load('blocks.npy').astype(float)
    gs=dense_blocks(g)
    for i in (10,18):
        p=np.array(refs[i])
        im,dist,rgb=readmap(i)
        print('Update',i,'fill',rgb)
        for model in ['affine','quadratic','UTM46S']:
            cf,res,loo=fit(gcp(),p,model)
            print(model,'RMS,LOO RMS,LOO max,px',np.round([np.mean(res**2)**.5,np.mean(loo**2)**.5,loo.max()],3),'centers',models(g[:,2,2],model)@cf)
        pixels=models(g)@cf
        print('center RGB',im[tuple(np.rint(pixels[[12,37]]).astype(int).T[::-1])])
        for t in [25,45,65]:
            pts=np.argwhere(dist<t)[:,::-1]
            tree=cKDTree((pts-cf[2])@np.linalg.inv(cf[:2]))
            for h in [g,gs]:
                d,idx=tree.query(gridcoords(h))
                stats(d,f'RGB<{t} n={len(d)//2}')
                if len(d)==50 and t==45:print('nearest pixels',pts[idx[[12,37]]])
    im=np.array(Image.open('atsbf53.png'))
    r,gr,b=im.astype(float).T
    raw=((r>200)&(gr>200)&(b<90)).T
    for h in [g,gs]:
        p=fit_atsb(h)
        print('Fig53 xy',p.reshape(2,-1,2)[:,len(p)//4])
        for n in [0,1,2,3]:
            mask=binary_closing(raw,iterate_structure(generate_binary_structure(2,2),n)) if n else raw
            hit=mask[tuple(np.rint(p).astype(int).T[::-1])]
            print('Closing radius',n,'yellow',hit.reshape(2,-1).sum(1),'of',len(hit)//2)
            if n==2:
                dd=cKDTree(np.argwhere(~mask)[:,::-1]).query(p)[0]
                stats(dd*1.53,'Fig53 nearest non-yellow (approx)')
if __name__=='__main__':run()
