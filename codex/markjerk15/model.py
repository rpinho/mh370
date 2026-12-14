"""Independent implementation. Complex plane N+iE, clockwise positive in radians."""
import csv,zipfile
import numpy as np
from scipy.interpolate import PchipInterpolator,CubicSpline,CubicHermiteSpline
from pyproj import Geod
PI=np.pi
DEG=PI/180
C=299792458
U=1646652500/C
D=3615152500/C
DT=8.027
R=60*1852/DEG
A=6378137.
E2=1-(1-1/298.257223563)**2
W=Geod(ellps='WGS84')
SP=Geod(a=R,b=R)
P0=np.array([18178400.,38050800.,390500.])
V0=np.array([1.50,-1.58,-83.21])
PM=np.array([18177500.,38051700.,440000.])
VM=np.array([1.60,-1.51,-81.88])
GS=np.array([-2368800.,4881100.,-3342000.])
IDEAL=42164000*np.array([np.cos(64.5*DEG),np.sin(64.5*DEG),0])
ORBITS=['linear','hermite']
GEOS=['plane','transport','sphere','wgs','height']
METHODS=['s1','pchip','s2','s4','s8','cubic']
with open('centers.csv') as f:
    sites={r['component']:(float(r['test_lon']),float(r['test_lat'])) for r in csv.DictReader(f)}
sites['nom']=(87.82659136,-37.94004827)
with open('clock.csv') as f:
    reference=float(next(csv.DictReader(f))['reference_s'])

def archive():
    with zipfile.ZipFile('boeing.zip') as z:
        assert not z.comment
        for e in z.infolist():
            with z.open(e) as f:
                assert f.readline().strip()==b'Time(sec),X(nm),Y(nm),Alt(ft)'
                rows=np.loadtxt(f,delimiter=',')
                assert np.array_equal(rows[:,0],np.arange(len(rows)))
                yield e.filename,rows[:,1:]*[1852,1852,.3048]

def recover(x):
    lat=x[:,1]/111120-37
    lon=x[:,0]/(111120*np.cos(lat*DEG))
    return np.stack((lon,lat,x[:,2]),axis=1)

base=dict(archive())['Case 04.csv']
def state(epoch,orbit):
    t=-30.584+DT*epoch
    if orbit=='linear':return P0+t*V0,V0
    assert orbit=='hermite'
    spline=CubicHermiteSpline([-600.,0.],[PM,P0],[VM,V0])
    return spline(t),spline(t,1)

def interp(k,p,t):
    return np.stack([np.interp(t,k,y) for y in p.T],axis=-1)
def curve(samples,method,t):
    k=np.arange(len(samples))
    if method.startswith('s'):
        n=int(method[1:])
        v=(samples[n:]-samples[:-n])/n
        return interp(k,samples,t),interp(k[:-n]+n/2,v,t)
    f=(PchipInterpolator if method=='pchip' else CubicSpline)(k,samples)
    return f(t),f(t,1)

def radii(lat,h=0.):
    q=1-E2*np.sin(lat)**2
    return A*(1-E2)/q**1.5+h,A/np.sqrt(q)+h
def unit(x):
    return x/np.sqrt((x*x).sum(axis=-1,keepdims=True))
def line(loc,sat):
    """ECEF unit direction to satellite in local ENU via longitude rotation."""
    lon,lat,h=loc
    c,s=np.cos(lat),np.sin(lat)
    X,Y,Z=sat
    normal=A/np.sqrt(1-E2*s*s)
    dx=X*np.cos(lon)+Y*np.sin(lon)-(normal+h)*c
    dy=Y*np.cos(lon)-X*np.sin(lon)
    dz=Z-((1-E2)*normal+h)*s
    d=np.sqrt(dx*dx+dy*dy+dz*dz)
    return (dy/d,(dz*c-dx*s)/d,(dz*s+dx*c)/d,
            ((X-(normal+h)*c*np.cos(lon))/d,(Y-(normal+h)*c*np.sin(lon))/d,dz/d))

def radio(geom,sat):
    lon,lat,h,v,up=geom
    S,V=sat
    e,n,u,xyz=line((lon,lat,h),S)
    e0,n0,_,_=line((lon,lat,0.),IDEAL)
    fixed=112-D*np.dot(V,unit(S-GS))-U*sum(k*d for k,d in zip(V,xyz))
    return fixed,U*((e-e0)*v.imag+(n-n0)*v.real),U*u*up,U*u

def inv(anchor,lon,lat,ell=W):
    a,b,d=ell.inv(np.full(lon.shape,anchor[0]),np.full(lat.shape,anchor[1]),lon,lat)
    return d*np.exp(1j*DEG*a),np.exp(1j*DEG*(b+180-a))

def path(method,geo,time):
    p=base if geo in ['plane','transport'] else recover(base)
    pts,speeds=curve(p,method,time)
    x,y,h=np.moveaxis(pts,-1,0)
    dx,dy,dh=np.moveaxis(speeds,-1,0)
    if geo in ['plane','transport']:
        dist=(y-p[-1,1])+1j*(x-p[-1,0])
        vel=dy+1j*dx
    else:
        ell=SP if geo=='sphere' else W
        dist,turn=inv(p[-1,:2],x,y,ell)
        mer,east=(R,R) if geo=='sphere' else radii(y*DEG,h if geo=='height' else 0.)
        vel=DEG*(dy*mer+1j*dx*np.cos(y*DEG)*east)/turn
    return dist,h,vel,dh

def place(path,geo,site,theta,mirror):
    delta,h,v,up=path
    if mirror:delta,v=np.conj(delta),np.conj(v)
    ang=np.angle(delta)+theta
    az=ang/DEG
    length=np.broadcast_to(abs(delta),az.shape)
    lon,lat,back=W.fwd(np.full_like(az,site[0]),np.full_like(az,site[1]),az,length)
    velocity=v*np.exp(1j*theta)
    if geo!='plane':velocity=velocity*np.exp(1j*DEG*(back+180-az))
    return lon*DEG,lat*DEG,h,velocity,up
def save(name,rows):
    with open(name,'w') as f:
        w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
        w.writeheader()
        for r in rows:w.writerow({k:round(float(v),9) if isinstance(v,(float,np.floating)) else v for k,v in r.items()})
