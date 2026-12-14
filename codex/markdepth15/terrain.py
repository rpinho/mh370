from pathlib import Path
import numpy as np
import csv,json,zipfile,hashlib,sys
from pyproj import Geod,Transformer
import rasterio
from rasterio.windows import Window
from scipy.ndimage import map_coordinates
from scipy.signal import fftconvolve
from shapely.geometry import Point,MultiLineString
from shapely import transform
from rasterio.io import MemoryFile
root=Path('../..')
proj=Transformer.from_crs(4326,3857,always_xy=True)
g=Geod(ellps='WGS84')
def critical(z):
    f=np.arange(1,z.shape[-1])/(z.shape[-1]-1)
    return np.maximum(0,((z[...,1:]-z[...,:1])/f+z[...,:1]-z[..., -1:]).max(axis=-1))
def validate():
    rng=np.random.default_rng(1414)
    n=4096
    f=np.linspace(0,1,41)
    p=rng.uniform(-6000,-1000,(n,1))+rng.uniform(-400,400,(n,1))*f
    assert (critical(p)<1e-8).all()
    i=rng.integers(1,len(f)-1,n)
    drop=rng.uniform(1,65,n)
    p[np.arange(n),i]-=drop
    assert (critical(p)<1e-8).all()
    p[np.arange(n),i]+=2*drop
    h=critical(p)
    assert np.max(abs(h-drop/f[i]))<1e-8
    # Explicit sightline checked one sample at a time, independently of critical calculation.
    test=rng.uniform(20,80,n)
    blocked=np.array([any(z[j]>z[0]*(1-f[j])+(z[-1]+v)*f[j] for j in range(1,40)) for z,v in zip(p,test)])
    assert np.array_equal(blocked,h>test)
    p[np.arange(n),i]=np.nan
    assert np.isnan(critical(p)).all()
    print('4096 plane and valley nulls, 4096 ridge and missing inputs, direct line-of-sight disagreements 0')
def targets():
    return [(int(r['component']),float(r['test_lon']),float(r['test_lat']),float(r['lower_m'])) for r in csv.DictReader(open(root/'markfullscan/src/primary_refined.csv')) if r['has_disk']=='yes']
def sample(ds,x,y,reach=11500):
    xx,yy=proj.transform(x,y)
    lat=np.deg2rad(y)
    q=np.sqrt(1-.00669437999*np.sin(lat)**2)
    step=ds.transform.a
    sx=step*np.cos(lat)/q
    sy=step*np.cos(lat)*(1-.00669437999)/q**3
    i,j=ds.index(xx,yy)
    r=int(np.ceil(reach/min(sx,sy)))
    w=Window(j-r,i-r,2*r+1,2*r+1)
    a=ds.read(1,window=w,boundless=True,masked=True).astype('f8').filled(np.nan)
    assert np.isfinite(a).sum()==(a>-1e6).sum()
    ri,rj=(~ds.window_transform(w))*(xx,yy)
    return a,np.array([rj-.5,ri-.5]),np.array([-sy,sx])
def noaa():
    j=json.load(open('research/noaa.json'))
    assert 'error' not in j and not j.get('exceededTransferLimit',False)
    print('NOAA regional features',len(j['features']))
    crs=Transformer.from_crs(4326,'+proj=aeqd +lat_0=-34 +lon_0=94 +ellps=WGS84',always_xy=True)
    lines=[transform(MultiLineString(q["geometry"]["paths"]),crs.transform,interleaved=False) for q in j['features']]
    for name,x,y,r in targets():
        pt=Point(*crs.transform(x,y))
        d=[pt.distance(l) for l in lines]
        print(name,'NOAA approximate nearest line km',round(min(d)/1e3,2),'year',j['features'][np.argmin(d)]['attributes']['SURVEY_YEAR'])
def profile(a,center,steps,offsets,reach,rotate=0,n=40):
    ang=np.deg2rad(np.arange(16)*22.5+rotate)
    unit=np.c_[np.cos(ang),np.sin(ang)]
    rays=reach*unit[:,None,:]*np.linspace(0,1,n+1)[None,:,None]
    result=[]
    for sub in np.array_split(offsets,max(1,len(offsets)//256)):
        q=center+(sub[:,None,None,:]+rays[None,...])/steps
        z=map_coordinates(a,np.moveaxis(q,-1,0),order=1,prefilter=False,cval=np.nan)
        result.append(critical(z))
    return np.vstack(result)
def ratio(null,x):
    valid=np.isfinite(null)
    return round(float(np.mean(null[valid]>=x)),4) if valid.sum()>=50 and np.isfinite(x) else None
def plane(a,center,steps,offsets,r):
    u,v=np.indices(a.shape)
    d=np.hypot((u-center[0])*steps[0],(v-center[1])*steps[1])
    m=(d<=r)&np.isfinite(a)
    if m.sum()<4:return m.sum(),None,None
    dy,dx=(u[m]-center[0])*steps[0],(v[m]-center[1])*steps[1]
    X=np.stack([dx,dy,np.ones_like(dx)],axis=1)
    beta=np.linalg.lstsq(X,a[m],rcond=None)[0]
    return m.sum(),round(float(np.rad2deg(np.arctan(np.linalg.norm(beta[:2])))),2),round(float(np.ptp(a[m])),2)
def intensity(src,x,y,r,offsets):
    a,c,steps=sample(src,x,y)
    d=np.hypot((np.arange(a.shape[0])[:,None]-c[0])*steps[0],(np.arange(a.shape[1])[None,:]-c[1])*steps[1])
    valid=np.isfinite(a);disk=d<=r
    entries=dict(back_valid_pct=round(float(valid[disk].mean()*100),1),back_n=valid[disk].sum())
    if entries['back_valid_pct']<90:return entries
    # Use the same projected center convention for actual and translated disks.
    def smooth(inner,outer):
        radius=int(np.ceil(outer/np.min(abs(steps))))
        q=np.arange(-radius,radius+1)
        rr=np.hypot(q[:,None]*steps[0],q[None,:]*steps[1])
        w=((rr<=outer)&(rr>=inner)).astype(float)
        num=fftconvolve(np.nan_to_num(a),w,mode='same')
        den=fftconvolve(valid.astype(float),w,mode='same')
        i,j=np.rint(c+offsets/steps).astype(int).T
        return np.where(den[i,j]>=w.sum()*.9,num[i,j]/np.maximum(den[i,j],1),np.nan)
    delta=smooth(0,r)-smooth(max(600,r*1.2),max(1600,r*1.8))
    entries.update(back_residual=round(float(delta[0]),3),back_ctrl=np.isfinite(delta[1:]).sum(),back_tail=ratio(abs(delta[1:]),abs(delta[0])))
    return entries
def write(f,records):
    with open(f,'w') as o:
        w=csv.DictWriter(o,fieldnames=list(dict.fromkeys(k for r in records for k in r)),lineterminator='\n')
        w.writeheader();w.writerows(records)
def main():
    validate()
    noaa()
    res=[];details=[]
    with zipfile.ZipFile('../optimal.zip') as z:
        with MemoryFile(z.read('SI46/SI46_45m.tif')) as mem,mem.open() as src:
            print('Optimal tile',src.dtypes,src.crs,src.res)
            assert src.dtypes==('uint8',)*3
    with rasterio.open(root/'records/grid.tif') as dem,rasterio.open(root/'turnsurvey/raw/grid0.tif') as back:
        assert dem.crs.to_epsg()==back.crs.to_epsg()==3857
        assert dem.transform.a==150 and back.transform.a==30
        for name,x,y,r in targets():
            rng=np.random.default_rng(name+25590)
            ang=rng.uniform(-np.pi,np.pi,4096)
            off=np.c_[np.cos(ang),np.sin(ang)]*np.sqrt(rng.uniform(2000**2,8000**2,(4096,1)))
            offsets=np.vstack([[0.,0.],off])
            a,c,steps=sample(dem,x,y)
            z=map_coordinates(a,c[:,None],order=1,prefilter=False)[0]
            count,slope,relief=plane(a,c,steps,off,r)
            row=dict(id=name,r=round(r,1),center_m=round(float(z),1),cell_m=round(float(steps[1]),2),diameter_cells=round(float(r*2/steps[1]),2),disk_n=count,disk_plane_deg=slope,disk_span_m=relief)
            for reach in [500,1000]:
                H=profile(a,c,steps,offsets,reach)
                pts=H[0]
                pair=np.minimum(H[:,:8],H[:,8:]).max(axis=1)
                largest=H.max(axis=1)
                fractions=np.isfinite(largest[1:]).sum()
                beyond=np.array([[0.,0.],[0,.5],[0,-.5],[.5,0],[-.5,0]])*steps
                small=np.vstack([profile(a,c,steps,beyond,reach,rot,100) for rot in [0,11.25]])
                single=small.max(axis=1)
                both=np.minimum(small[:,:8],small[:,8:]).max(axis=1)
                details.append(dict(id=name,range=reach,ray_count=int(np.isfinite(pts).sum()),valid_controls=fractions,peak=round(float(largest[0]),2),pair=round(float(pair[0]),2),peak_tail=ratio(largest[1:],largest[0]),pair_tail=ratio(pair[1:],pair[0]),max_shift=round(float(single.max()),2),max_pair_shift=round(float(both.max()),2),**{f'blocked{height}':int((pts>height).sum()) if np.all(np.isfinite(pts)) else '' for height in [20,40,80]}))
                if reach==1000:
                    row.update(h1km=details[-1]['peak'],pair1km=details[-1]['pair'],tail=details[-1]['peak_tail'])
            row.update(intensity(back,x,y,r,offsets))
            res.append(row)
            print(name,row['disk_n'],row['h1km'],row['pair1km'],row['back_valid_pct'],flush=True)
    write('sites.csv',res);write('visibility.csv',details)
if __name__=='__main__':main()
