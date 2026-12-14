import numpy as np
from pyproj import Geod
from scipy.spatial import cKDTree
import csv
geo=Geod(ellps='WGS84')
TAU=np.pi*2
P=np.arange(400,4001,10)
def wrap(x,period=180):return (x+period/2)%period-period/2
def project(lat,lon,x,y):
    az,_,r=geo.inv(np.full_like(x,lon),np.full_like(y,lat),x,y)
    return np.stack((r*np.sin(np.deg2rad(az)),r*np.cos(np.deg2rad(az))),axis=-1)
def rotate(en,deg):
    c,s=np.cos(np.deg2rad(deg)),np.sin(np.deg2rad(deg))
    return en[...,0]*s+en[...,1]*c,en[...,0]*c-en[...,1]*s
def mode(h):
    raw=np.arange(180)
    dif=abs(wrap(h[:,None]-raw))
    peak=raw[(dif<=10).sum(0).argmax()]
    return (peak+np.median(wrap(h-peak)[abs(wrap(h-peak))<=10]))%180
def strongest(m):
    peak=np.ones(m.shape,bool)
    peak[...,1:]&=m[...,1:]>=m[...,:-1]
    peak[...,:-1]&=m[...,:-1]>=m[...,1:]
    strong=peak&(m>=.95*m.max(axis=-1,keepdims=True))
    return m.shape[-1]-1-strong[...,::-1].argmax(axis=-1)
def fit(en,axis):
    ang=axis+np.arange(-4,4.01,.25)
    z=rotate(en[None,:,:],ang[:,None])[1]
    f=z[:,None,:]*(TAU/P[None,:,None])
    c=np.cos(f).mean(2)+1j*np.sin(f).mean(2)
    strength=abs(c)
    m=strength.max(0)
    k=int(strongest(m))
    j=strength[:,k].argmax()
    phase=np.angle(c[j,k])/TAU
    lane=np.round(z[j]/P[k]-phase)
    main=(abs(P-P[k])<.1*P[k])
    alt=np.argmax(m*(~main))
    return ang[j],P[k],phase*P[k],m[k],len(np.unique(lane)),P[alt],m[alt]
def targets():
    return list(csv.DictReader(open('pairs.csv')))
def centers():
    return np.array([[float(i['lat']),float(i['lon'])] for i in targets()])
def controls():
    rnd=np.random.default_rng(552112)
    p=P[::10]
    inp=shuffled=0
    for _ in range(64):
        d=rnd.choice(p,(64,1))
        k=rnd.integers(-6,7,(64,80))
        z=(k+rnd.uniform(-.49,.49,(64,1))+rnd.normal(0,.02,k.shape))*d
        def best(z):
            a=z[...,None]*TAU/p
            m=np.hypot(np.cos(a).mean(1),np.sin(a).mean(1))
            index=strongest(m)
            return p[index],m[np.arange(len(z)),index]
        recovered,score=best(z)
        inp+=((recovered==d[:,0])&(score>=.5)).sum()
        _,s=best(rnd.uniform(-15000,15000,z.shape))
        shuffled+=(s>=.5).sum()
    print('comb injected / scrambled',inp,shuffled)
    assert inp==4096 and shuffled==0
    for _ in range(16):
        deg=rnd.uniform(0,180)
        p=rnd.choice(P)
        origin=rnd.uniform(-.4,.4)*p
        y=rnd.integers(-4,5,100)*p+origin
        x=rnd.uniform(-12000,12000,100)
        a=np.deg2rad(deg)
        en=np.column_stack([x*np.sin(a)+y*np.cos(a),x*np.cos(a)-y*np.sin(a)])
        angular,pitch,phase,_,_,_,_=fit(en,deg+rnd.integers(-8,9)*.25)
        assert abs(angular-deg)<.01 and p==pitch and abs(phase-origin)<.01
if __name__=='__main__':controls()
