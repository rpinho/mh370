import numpy as np
import scipy.ndimage as ndi
from pyproj import Geod
import csv
G=Geod(ellps='WGS84')
lat,lon=-33.17799,95.19659
def sample(m,xe,ye,x,y):
    i=np.searchsorted(xe,x,side='right')-1
    j=np.searchsorted(ye,y,side='right')-1
    return np.where((i>=0)&(i<m.shape[1])&(j>=0)&(j<m.shape[0]),m[np.clip(j,0,m.shape[0]-1),np.clip(i,0,m.shape[1]-1)],-1)
def axes(tiles):
    # Common partition restricted to the native GP region's bounding box.
    lines=[]
    for k in [1,2]:
        bounds=tiles[0][k]
        combined=np.unique(np.concatenate([a[k] for a in tiles]))
        lines.append(combined[(combined>=bounds[0])&(combined<=bounds[-1])])
    return lines
def partition(tiles):
    x,y=axes(tiles)
    midx=(x[1:]+x[:-1])[None,:]*.5
    midy=(y[1:]+y[:-1])[:,None]*.5
    inside=sample(*tiles[0],midx,midy)==1
    area=(np.diff(y)[:,None]*np.diff(x)[None,:])[inside]
    values=np.array([sample(*q,midx,midy)[inside] for q in tiles[1:]])
    return area,values
def literal(a,b):
    z,x,y=a
    m,u,v=b
    # Every pair of native rectangles, independent of partition code.
    dx=np.maximum(0,np.minimum(x[1:,None],u[None,1:])-np.maximum(x[:-1,None],u[None,:-1]))
    dy=np.maximum(0,np.minimum(y[1:,None],v[None,1:])-np.maximum(y[:-1,None],v[None,:-1]))
    return (z*(dy@((m>0)&(m!=256))@dx.T)).sum()
def validate():
    rng=np.random.default_rng(93583)
    for t in range(4096):
        z=rng.integers(0,2,(6,7))
        m=rng.choice([0,256,1,42],(7,8))
        a=(z,np.arange(8.),np.arange(7.))
        d=rng.uniform(.6,1.6,2)
        h=rng.uniform(-2,2,2)
        b=(m,np.arange(9)*d[0]+h[0],np.arange(8)*d[1]+h[1])
        ar,(v,)=partition([a,b])
        assert abs(ar.sum()-z.sum())<1.e-10
        assert abs(ar[(v>0)&(v!=256)].sum()-literal(a,b))<1.e-10
        # Random planted solid rectangle, and one separated diagonal pixel.
        nx,ny=rng.integers(2,30,2)
        a=np.pad(np.ones((ny,nx),bool),2)
        a[1,1]=True
        assert ndi.label(a)[1]==2 and ndi.label(a,np.ones((3,3)))[1]==1
        assert ndi.distance_transform_edt(a).max()==(min(nx,ny)+1)//2
    print('4096 rectangle overlays verified and 4096 shape checks passed')
if __name__=='__main__':validate()
