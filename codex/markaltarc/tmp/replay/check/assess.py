from pathlib import Path
import sys,json,csv,zipfile
import numpy as np, shapely as sh
from pyproj import Geod,Transformer
from scipy.interpolate import CubicHermiteSpline
from scipy.spatial import cKDTree

ROOT=Path('../../markradio15/src')
G=Geod(ellps='WGS84')
K=2e6/299792458
ground=np.array([-2368800.,4881100.,-3342000.])
t=np.array([-30.584,-22.557])
p0=np.array([18178400.,38050800.,390500.])
v0=np.array([1.50,-1.58,-83.21])
sat=np.array([CubicHermiteSpline([-600,0],[[18177500.,38051700.,440000.],p0],[[1.6,-1.51,-81.88],v0])(t),p0+t[:,None]*v0])
def norm(v):return np.linalg.norm(v,axis=-1)
def xyz(lon,lat,alt=0):
    u,v=np.deg2rad(lon),np.deg2rad(lat)
    ecc=1-(1-1/298.257223563)**2
    n=6378137/np.sqrt(1-ecc*np.sin(v)**2)
    r=(n+alt)*np.cos(v)
    return np.stack(np.broadcast_arrays(r*np.cos(u),r*np.sin(u),(n*(1-ecc)+alt)*np.sin(v)),-1)
def delay(x,y,h,S):
    return K*(norm(xyz(x,y,h)-S)+norm(ground-S))-495679
def arc(y):
    s=sat[0,0]
    a=xyz(0,y)
    r=a[...,0]; z=a[...,2]-s[2]
    b=norm(s[:2]); d=(18400+495679)/K-norm(ground-s)
    return np.rad2deg(np.arctan2(s[1],s[0])+np.arccos((r*r+b*b+z*z-d*d)/(2*r*b)))
lat=np.linspace(-39,-33,60001); lon=arc(lat)
assert np.all(np.diff(lon)>0) and 84<lon.min()<lon.max()<100
err=np.max(112000*np.diff(lat)+96000*np.diff(lon))/2+.02
tree=cKDTree(xyz(lon,lat))
def dist(x,y,radius=0):
    d,i=tree.query(xyz(x,y))
    upper=G.inv(x,y,lon[i],lat[i])[2]+.02
    lower=np.maximum(0,d-err)
    outside=delay(x,y,0,sat[0,0])>18400
    return np.where(outside,lower,-upper)-radius,np.where(outside,upper,-lower)+radius
def controls():
    sys.path.insert(0,str(ROOT))
    import geo
    rnd=np.random.default_rng(100515); n=4096
    y=rnd.uniform(-36.4,-35.6,n)
    x=arc(y)
    assert np.max(abs(geo.terms(x,y,0,0,'hermite')[0]-18400))<1e-6
    x+=rnd.choice([-1,1],n)*rnd.uniform(.08,1.2,n)
    side=np.sign(x-arc(y))
    c=rnd.integers(1,33,n)*dx/2; d=dy/2; rad=np.hypot(96000*c,112000*d)+.01
    xx=x+c*rnd.uniform(-1,1,n); yy=y+d*rnd.uniform(-1,1,n)
    lo,hi=dist(x,y,rad)
    exact=np.array([geo.closest(i,j) for i,j in zip(xx,yy)])
    assert ((lo<=exact)&(hi>=exact)&(side*exact>0)).all()
    for k,m in enumerate(['hermite','linear']):
        for j in range(2):
            h=rnd.uniform(0,14000,n)
            ref=geo.terms(xx,yy,h,j,m)[0]
            assert abs(delay(xx,yy,h,sat[k,j])-ref).max()<1e-6
            assert (abs(ref-delay(x,y,h,sat[k,j]))<K*1.003*rad).all()
    rect=sh.box(x-c,y-d,x+c,y+d)
    assert sh.contains(rect,sh.points(xx,yy)).all()
    assert not sh.intersects(rect,sh.points(xx+2.5*c,yy)).any()
    print(n,'nominal injections, off-arc enclosures, in/out map controls')
    print(n*4,'independent timing enclosure comparisons')
dx=.000275;dy=.000225; west=84.98;north=-32.61
def spans(key):
    q=np.load('../../markwide/src/dhj0valid_enclosed.npz')[key]
    return q[q[:,0]==1005,1:].astype(int)
def blocks(q,stride):
    i,c,d=q.T
    size=(d-c+stride-1)//stride
    ii=np.repeat(np.arange(len(q)),size)
    l=c[ii]+stride*(np.arange(len(ii))-np.repeat(size.cumsum()-size,size))
    r=np.minimum(l+stride,d[ii])
    x=west+dx*(l+r)/2;y=north-dy*(i[ii]+.5)
    radius=np.hypot((r-l)*dx*48000,dy*56000)+.02
    return x,y,radius
def arc_bounds(key):
    q=spans(key);cnt=(q[:,2]-q[:,1]).sum()
    print(key,'cells',cnt)
    assert cnt==dict(possible=1220191,witness=1202534)[key]
    x,y,r=blocks(q,16)
    lo,hi=dist(x,y,r)
    print('coarse range',lo.min(),hi.max(),'m')
    active=(lo<=hi.min())|(hi>=lo.max())
    x,y,r=blocks(q,1)
    # Keep all possible 1-cell extrema via enclosing 16-cell test
    size=q[:,2]-q[:,1]
    idx=np.arange(cnt)-np.repeat(size.cumsum()-size,size)
    ids=np.cumsum(idx%16==0)-1
    m=active[ids]
    assert ((x>91)&(x<93)&(y>-37)&(y<-35)).all()
    print('refining',m.sum(),'cells')
    xx=x[m];yy=y[m];pad=r[m] if key=='possible' else 0
    lo,hi=dist(xx,yy,pad)
    print('signed distance outer [m]',lo.min(),hi.max(),'inner',hi.min(),lo.max())
    print('outer sample',xx[lo.argmax()],yy[lo.argmax()],'inner sample',xx[hi.argmin()],yy[hi.argmin()])
    if key=='possible':
        for s in sat:
            for u in s:
                z=delay(x,y,0,u)
                print('BTO outer zero height [us]',z.min()-K*r.max(),z.max()+K*r.max())
                z=delay(x,y,14000,u)
                print('BTO outer 14 km [us]',z.min()-K*r.max()*1.003,z.max()+K*r.max()*1.003)
def maps():
    def read(name):return [sh.geometry.shape(f['geometry']) for f in json.load(open(ROOT/name))['features']]
    a=read('areas.geojson');o=read('oi_coverage.geojson')
    q=spans('possible')
    i,l,r=q.T
    boxes=sh.box(west+l*dx,north-(i+1)*dy,west+r*dx,north-i*dy)
    x,y,_=blocks(spans('witness'),1)
    tr=Transformer.from_crs(4326,'+proj=aeqd +lat_0=-36 +lon_0=92.25 +ellps=WGS84',always_xy=True)
    proj=lambda g:sh.transform(sh.segmentize(g,.001),tr.transform,interleaved=False)
    union=sh.union_all(boxes)
    u=proj(union)
    for name,p in [('web18',sh.union_all(a[6:11])),('other18',o[0]),('web25',a[25]),('other25',sh.union_all([o[i] for i in (2,3,6)]))]:
        assert p.is_valid
        print(name,'witness centers covered',sh.contains_xy(p,x,y).sum(),'possible grid fraction',
              sh.area(sh.intersection(union,p))/sh.area(union),'min map separation [km]',sh.distance(u,proj(p))/1000)
if __name__=='__main__':
    if sys.argv[1]=='controls':controls()
    else:
        print('arc node half-step bound [m]',err)
        for key in ('possible','witness'):arc_bounds(key)
        maps()
