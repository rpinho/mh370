from outcomes import *
import rasterio as rio
from scipy.ndimage import gaussian_filter1d
from scipy.stats import rankdata
x=np.arange(-7995,8000,10)
along=np.arange(2020,8000,40)
freq=TAU/P
def extract(ds,lat,lon,angle):
    # Orthogonal transects in local geodesic coordinates on both flanks.
    a=np.deg2rad(angle)
    y=np.concatenate((-along,along))[:,None]
    e=np.sin(a)*y+np.cos(a)*x
    north=np.cos(a)*y-np.sin(a)*x
    az=np.degrees(np.arctan2(e,north))
    dist=np.hypot(e,north)
    lo,la,_=geo.fwd(np.full_like(az,lon),np.full_like(az,lat),az,dist)
    t=ds.transform
    ix=np.floor((lo-t.c)/t.a).astype(int)
    iy=np.floor((la-t.f)/t.e).astype(int)
    ok=(ix>=0)&(ix<ds.width)&(iy>=0)&(iy<ds.height)
    xi,yi=ix[ok],iy[ok]
    px=ds.read(1,window=((yi.min(),yi.max()+1),(xi.min(),xi.max()+1)))
    v=np.zeros(ix.shape,float)
    v[ok]=px[yi-yi.min(),xi-xi.min()]
    for b,c in centers():
        if abs(lat-b)>.15 or abs(lon-c)>.18:continue
        near=((lo-c)*90000)**2+((la-b)*110000)**2<=2001**2
        v[near]=0
    return v.reshape(2,len(along),-1)
def center(z,b):
    return (z*b).sum(1)/np.maximum(1,b.sum(1))
def profile(image,style):
    ok=image>0
    if style=='texture':
        img=np.zeros_like(image)
        img[:,:,1:]=abs(image[:,:,1:]-image[:,:,:-1])
        ok[:,:,1:]&=ok[:,:,:-1].copy()
        ok[:,:,0]=False
    else:img=image
    # Row-wise local baseline divided by nonzero support, with a half-km sigma.
    smooth=lambda a:gaussian_filter1d(a.astype(float),50,axis=2,mode='constant',truncate=3)
    b=smooth(ok)
    residual=img-smooth(img*ok)/np.maximum(.001,b)
    good=ok&(b>.7)
    prof=center(residual,good)
    support=good.sum(1)>=30
    return prof,support
def spectrum(z,b):
    # Different support on each flank, common cross-line locations.
    ok=b.all(0)
    v=z[:,ok]
    v=v-v.mean(1,keepdims=True)
    grid=x[ok]
    waves=np.exp(-1j*freq[:,None]*grid)
    c=(waves@v.T)/np.sqrt(len(grid)*(v*v).sum(1))
    coh=(c[:,0]*np.conj(c[:,1])).real
    return coh,np.abs(c),np.corrcoef(v)[0,1],len(grid)
def contrast(prof,ok,p,off):
    # Compare bands within 1/16 pitch of a fitted line, a quarter, and halfway.
    d=abs(wrap((x-off)/p,1))
    bins=[abs(d-v)<.0625 for v in (0,.25,.5)]
    vals=[]
    for side in range(2):
        v=prof[side]
        s=ok[side]
        vals.append([v[s&m].mean() if (s&m).any() else np.nan for m in bins])
    return np.mean(vals,axis=0)
def main():
    with rio.Env(GDAL_CACHEMAX=450000000),rio.open('../../surveygap/raw/gp.tif') as ds,open('imagery.csv','w') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow('id style support correlation shared_peak shared_strength flank1 flank2 F H2 H3 H4 line quarter half'.split())
        for j,((lat,lon),fit) in enumerate(zip(centers(),read('fit')),1):
            p=int(fit['pitch'])
            off=float(fit['offset'])
            image=extract(ds,lat,lon,float(fit['fitted']))
            for style in ('intensity','texture'):
                z,b=profile(image,style)
                np.savez(f"tmp/p{j}_{style}.npz",z=z,b=b)
                coh,c,cor,m=spectrum(z,b)
                idx=[np.argmin(abs(P-p/k)) for k in [1,2,3,4]]
                row=(j,style,m,cor,P[coh.argmax()],coh.max(),*P[c.argmax(0)],*coh[idx],*contrast(z,b,p,off))
                out.writerow([round(t,6) if isinstance(t,float) else t for t in row])
if __name__=='__main__':main()
