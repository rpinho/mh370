import os
import numpy as np, rasterio, glob
from rasterio.windows import Window
W="."
GA=os.environ["GA"]
S=os.environ["TILES"]
A=6378137.0
def merc_y(lat): return A*np.log(np.tan(np.pi/4+np.deg2rad(lat)/2))
with rasterio.open(GA) as s:
    T=s.transform; print(T, s.nodata, s.block_shapes, s.compression, s.descriptions, s.tags(1))
    c0=int(np.floor((A*np.deg2rad(85.5)-T.c)/150))-8; c1=int(np.ceil((A*np.deg2rad(97.5)-T.c)/150))+8
    r0=int(np.floor((T.f-merc_y(-32.0))/150))-8; r1=int(np.ceil((T.f-merc_y(-39.0))/150))+8
    print("window rows",r0,r1,"cols",c0,c1)
    z=s.read(1,window=Window(c0,r0,c1-c0,r1-r0))
    nod=s.nodata
v=(z!=nod)&np.isfinite(z)&(z<0)&(z>-11000)
print("shape",z.shape,"valid frac",v.mean(),"minmax",z[v].min(),z[v].max(), "n>=0", int(((z!=nod)&(z>=0)).sum()))
np.save(W+"/out/ga_win.npy",np.where(v,z,np.nan).astype(np.float32)); np.save(W+"/out/ga_win_meta.npy",np.array([r0,c0,T.c,T.f]))
# tiles
for sub in ("small","wide","mask"):
    with rasterio.open(f"{S}/{sub}/bathy_S35_36.tif") as s:
        a=s.read(1); print(sub,a.shape,a.dtype,"nan",np.isnan(a).mean(),"min",np.nanmin(a),"max",np.nanmax(a),"uniq",np.unique(a[np.isfinite(a)])[:8], "n uniq",np.unique(a[np.isfinite(a)]).size, s.bounds, s.res)
# is wide a superset of small? compare overlapping region nearest
with rasterio.open(f"{S}/small/bathy_S35_36.tif") as s1, rasterio.open(f"{S}/wide/bathy_S35_36.tif") as s2, rasterio.open(f"{S}/mask/bathy_S35_36.tif") as s3:
    a1=s1.read(1); a2=s2.read(1); a3=s3.read(1)
    lon1=s1.bounds.left+(np.arange(a1.shape[1])+.5)*s1.res[0]; j=((lon1-s2.bounds.left)/s2.res[0]-.5)
    print("col offset frac", j[:3], j[-3:])
    jj=np.round(j).astype(int); d=a1-a2[:,jj]; print("small vs wide nearest: absdiff med/p99/max",np.nanmedian(np.abs(d)),np.nanpercentile(np.abs(d),99),np.nanmax(np.abs(d)))
    print("mask vs wide equal?",np.array_equal(a2,a3,equal_nan=True),"diff count",int((a2!=a3).sum()), "mask nan frac",np.isnan(a3).mean(),"wide nan frac",np.isnan(a2).mean())
    dd=a2-a3; print("mask-wide where both finite: max abs",np.nanmax(np.abs(dd)))
