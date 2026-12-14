import csv
import numpy as np
import cv2
from pathlib import Path
from pyproj import Geod
import rasterio
from rasterio.windows import Window
cv2.setNumThreads(1)
geod=Geod(ellps='WGS84')
root=Path('../../markgeo15/src')
def read(name):return list(csv.DictReader(open(root/(name+'.csv'))))
def save(name,labels,rows):
    with open(name+'.csv','w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(labels.split())
        for r in rows:w.writerow([round(float(x),7) if isinstance(x,(float,np.floating)) else x for x in r])
def geometry():
    pos={int(r['id']):(float(r['lon']),float(r['lat'])) for r in read('components') if r['source']=='gp4'}
    pairs={}
    for r in read('tight'):
        if r['source']!='gp4':continue
        i,j=int(r['i']),int(r['j'])
        a,b=pos[i],pos[j]
        mid=np.mean([a,b],axis=0)
        assert geod.inv(*mid,float(r['lon']),float(r['lat']))[2]<.2
        pairs[i]=(j,mid,a,b)
    assert len(pairs)==18
    return pairs

binm=20.
N=8192
freq=np.arange(int(np.ceil(N*binm/3500)),int(np.floor(N*binm/350))+1)
headings=np.arange(20.,70.01,.5)
def fft(a):return np.fft.rfft(a,n=N,axis=-1)/np.shape(a)[-1]
def cross(z):return (z[0]*np.conj(z[1])).real
def phase(z):return np.angle(z)/(2*np.pi)
def uv(angle):return np.cos(np.deg2rad(angle)), -np.sin(np.deg2rad(angle))
def spectrum(X,Y,M,vals,angles=headings):
    use=M!=0
    x,y=X[use],Y[use]
    side=(M[use]>0).astype(int)
    wt=np.bincount(side,minlength=2)
    assert wt.min()>1000
    ob=np.array([v[use]for v in vals])
    z=np.empty((2,len(vals),len(angles),2*freq[-1]+1),dtype=complex)
    for num,angle in enumerate(angles):
        c,s=uv(angle)
        idx=np.rint((x*c+y*s)/binm).astype(int)%N+N*side
        for k,v in enumerate(ob):
            profile=np.bincount(idx,v,minlength=N*2).reshape(2,N)
            z[:,k,num]=np.fft.rfft(profile,axis=1)[:,:z.shape[-1]]/wt[:,None]
    return z
def peak(score,angles=headings):
    a,i=np.unravel_index(score[:,freq].argmax(),(len(angles),len(freq)))
    return a,freq[i]
def delta(a,b):return abs((a-b+.5)%1-.5)

def prepare(x,y,raw,secondary,ok,mids,dist,radius=6300,outer=6900,inner=1500):
    along=(x+y)/np.sqrt(2)
    across=(x-y)/np.sqrt(2)
    valid=ok&(abs(along)>inner+50)&(abs(along)<outer)&(abs(across)<radius)
    for dx,dy in mids:
        if max(abs(dx),abs(dy))<13000:
            valid &= (x-dx)**2+(y-dy)**2 > 1300**2
    M=np.sign(along).astype('i')*valid
    assert abs(along[valid]).min()>inner+49.
    for dx,dy in mids:assert np.min((x[valid]-dx)**2+(y[valid]-dy)**2)>1299**2
    def detrend(signal):
        v=signal.astype('f')
        def blur(a):return cv2.GaussianBlur(a,(0,0),600/dist)
        k=blur(valid.astype('f'))
        trend=blur(v*valid)/np.maximum(.001,k)
        a=v-trend
        for side in (-1,1):
            q=M==side
            u=a[q]
            b=np.clip(u,*np.percentile(u,[.5,99.5]))
            a[q]=(b-b.mean())/b.std()
        return a
    return M,[detrend(raw),detrend(secondary)]
def patch(dataset,center,allmid,stride=4,crop=False):
    lon,lat=center
    row,col=dataset.index(lon,lat)
    half=2060
    box=Window(col-half,row-half,2*half+1,2*half+1)
    image=dataset.read(1,window=box,boundless=True,fill_value=0)
    valid=(image>0)&(image!=256)
    keep=cv2.erode(valid.astype('uint8'),np.ones((13,13),'uint8'))[::stride,::stride]>0
    signal=np.sqrt(image.astype('f'))
    m=cv2.blur(signal,(5,5))[::stride,::stride].copy()
    q=cv2.blur(signal*signal,(5,5))[::stride,::stride]
    spread=np.sqrt(np.maximum(q-m*m,0))
    t=dataset.window_transform(box)
    xx=t.c+(np.arange(0,image.shape[1],stride)+.5)*t.a
    yy=t.f+(np.arange(0,image.shape[0],stride)+.5)*t.e
    def cart(a,b):
        az,_,r=geod.inv(*np.broadcast_arrays(lon,lat,a,b))
        return r*np.sin(np.deg2rad(az)),r*np.cos(np.deg2rad(az))
    # use exact local geodesic coordinates for each sampled point
    x,y=cart(*np.meshgrid(xx,yy))
    mids=np.column_stack(cart(*allmid.T))
    win=([5200,5800,1900] if crop else [])
    M,vals=prepare(x,y,m,spread,keep,mids,5*stride,*win)
    return x,y,M,vals
