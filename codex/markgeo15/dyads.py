import numpy as np
from scipy.spatial import cKDTree
from pyproj import Geod

centers=np.arange(250,1451,150)
headings=np.arange(10,168,22.5)
target=4*8+6
N=4096
geo=Geod(ellps='WGS84')

def scales(lat):
    # Longitude and latitude lengths on WGS84, metres per degree
    a=6378137
    f=1/298.257223563
    e2=f*(2-f)
    t=np.deg2rad(lat)
    q=1-e2*np.sin(t)**2
    return a*np.pi/180*np.cos(t)/np.sqrt(q),a*np.pi/180*(1-e2)/q**1.5

def pairs(xy,r):
    a,b=cKDTree(xy).query_pairs(r,output_type='ndarray').T
    return a,b

def vec(xy,a,b,north):
    # nominal coordinates easting, southing. Correct short vectors locally.
    dx,dy=(xy[b]-xy[a]).T
    mx,my=((xy[b]+xy[a])*.5).T
    sx,sy=scales(north-my/111000)
    dx*=sx/92000
    dy*=sy/111000
    return np.hypot(dx,dy),np.degrees(np.arctan2(dx,-dy))%180,mx,my

def pack(distance,angle,mx,my):
    u=np.floor((distance-250)/150).astype(int)
    v=np.floor((angle-10)/22.5).astype(int)
    block=(np.floor(mx/10000).astype(int)+5)*128+np.floor(my/10000).astype(int)+5
    assert ((block>=0)&(block<16384)).all()
    return u,v,block

def count(u,v,block):
    # two contributing bins on each axis. Sentinel 72 for out-of-range
    # distances. One vote per midpoint block and cell.
    def ids(u,v):
        return np.where((u>=0)&(u<9),u*8+(v%8),72)
    raw=np.hstack([ids(u,v),ids(u+1,v),ids(u,v+1),ids(u+1,v+1)])
    codes=np.tile(block,4)*128+raw
    return np.bincount(np.unique(codes)%128,minlength=73)[:72]

def similar(d,a,b):
    return np.minimum(d[a],d[b])>=0.7*np.maximum(d[a],d[b])

def test(xy,d,north,seed):
    a,b=pairs(xy,2500)
    s=similar(d,a,b)
    ij=pack(*vec(xy,a,b,north))
    score=count(*(x[s] for x in ij))
    ax,bx=a[s],b[s]
    # Keep all nominal pairs within 2500 m since the displacement alone
    # can erase up to 700 m, and scales exceed 0.97 times nominal.
    valid=(ij[0]>=-1)&(ij[0]<9)
    a,b=a[valid],b[valid]
    ij=[x[valid] for x in ij]
    block=np.floor(xy/20000).astype(int)
    z=block[:,0]*128+block[:,1]
    idx=z.argsort(kind='stable')
    rnd=np.random.default_rng(seed)
    results=np.empty((2,N,72),int)
    for t in range(N):
        rad=350*np.sqrt(rnd.random(len(xy)))
        ang=rnd.uniform(0,2*np.pi,len(xy))
        j=xy+rad[:,None]*np.column_stack((np.cos(ang),np.sin(ang)))
        results[0,t]=count(*pack(*vec(j,ax,bx,north)))
        dp=np.empty_like(d)
        dp[idx]=d[np.argsort(z+rnd.random(len(z)))]
        s=similar(dp,a,b)
        results[1,t]=count(*(x[s] for x in ij))
    return score,results
