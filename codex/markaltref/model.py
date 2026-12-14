"""Frozen broad case. Sensor order time1,time2,freq1,freq2. Frequency includes startup."""
import csv,zipfile
from pathlib import Path
import numpy as np
from pyproj import Geod
from scipy.interpolate import CubicHermiteSpline

BASE=Path('../../markaltjoint/src')
LON,LAT=92.4070625,-35.8235625
G=Geod(ellps='WGS84')
T=np.array([303.5,311.527])
C=299792458.
u,d=1646652500./C,3615152500./C
station=np.array([-2368800.,4881100.,-3342000.])
fixed=42164000.*np.r_[np.cos(np.deg2rad(64.5)),np.sin(np.deg2rad(64.5)),0]
sat=np.array([[18177500.,38051700.,440000.],[18178400.,38050800.,390500.]])
vel=np.array([[1.6,-1.51,-81.88],[1.50,-1.58,-83.21]])
ep=CubicHermiteSpline([-600.,0.],sat,vel)
seconds=np.array([-30.584,-22.557])
S=np.array([ep(seconds),sat[1]+seconds[:,None]*vel[1]])
V=np.array([ep(seconds,1),np.tile(vel[1],(2,1))])
models=['hermite','linear']
center=np.array([[18400,18380],[18422,18387]])
scale=np.array([[63,43],[94,30]])
observed=np.array([182.,-2.])
fit,=[r for r in csv.DictReader(open(BASE/'fits.csv')) if [r[i] for i in ('n','width','mode','cap')]==['32','0','broad','6']]
warm=float(fit['common'])+np.array([float(fit['extra']),0.])
raw=np.loadtxt(BASE/'broad_0_6.csv',delimiter=',',skiprows=1)
(_,H,W,_,_)=raw[np.isin(raw[:,0],T)].T
assert np.allclose([float(fit['v1']),float(fit['v2'])],W,rtol=0,atol=1e-7)
with zipfile.ZipFile('../../markradio15/src/boeing.zip') as z:
    chart=np.loadtxt(z.open('Case 04.csv'),skiprows=1,delimiter=',')
assert np.array_equal(chart[:,0],np.arange(len(chart)))
xy=chart[:,1:3]*1852
final=xy[-1]+np.loadtxt('../../markaltcontinue/src/trajectory.csv',delimiter=',',skiprows=1)[-1,1:3]
# Equal-spacing shape-preserving cubic, local coefficient calculation.
i=T.astype(int)
t=(T-i)[:,None]
def slope(k):
    a,b=xy[k]-xy[k-1],xy[k+1]-xy[k]
    return np.divide(2*a*b,a+b,out=np.zeros_like(a),where=a*b>0)
B=slope(i)
A=xy[i]
F=xy[i+1]-A
M,N=3*F-2*B-slope(i+1),B+slope(i+1)-2*F
alpha=np.radians(145)
R=np.array([[np.cos(alpha),-np.sin(alpha)],[np.sin(alpha),np.cos(alpha)]])
D=(A-final+t*(B+t*(M+t*N)))@R
U=(B+t*(2*M+3*t*N))@R
az=np.rad2deg(np.arctan2(*D.T))
dist=np.hypot(*D.T)

def norm(a):return np.linalg.norm(a,axis=-1)
def dot(a,b):return np.einsum('...i,...i->...',a,b)
def direction(a):return a/norm(a)[...,None]
def advance(x,y,heading,m):
    p,q=np.broadcast_arrays(x,y,heading,m)[:2]
    if p.size==1:
        args=[float(np.ravel(v)[0]) for v in [p,q,heading,m]]
        return tuple(np.full(p.shape,z) for z in G.fwd(*args)[:2])
    return G.fwd(*np.broadcast_arrays(x,y,heading,m))[:2]
def surface(x,y):
    lon,lat=np.radians(x),np.radians(y)
    sl,cl,st,ct=np.sin(lon),np.cos(lon),np.sin(lat),np.cos(lat)
    up=np.stack((cl*ct,sl*ct,st),axis=-1)
    east=np.stack((-sl,cl,0*sl),axis=-1)
    north=np.stack((-cl*st,-sl*st,ct),axis=-1)
    e=1-(1-1/298.257223563)**2
    pos=up*(6378137/np.sqrt(1-e*st*st))[...,None]*[1,1,1-e]
    return pos,east,north,up

def lighttime(X,s):
    return (norm(X-s)+norm(s-station))*(2.e6/C)-495679

def first(x,y,sea=False):
    if sea:X=surface(x,y)[0]
    else:
        P,_,_,r=surface(*advance(x,y,az[0],dist[0]))
        X=P+H[0]*r
    return lighttime(X,S[0,0])

def predict(x,y):
    x,y=np.broadcast_arrays(x,y)
    out=np.empty((*x.shape,2,4))
    for j in range(2):
        P,E,N,L=surface(*advance(x,y,az[j],dist[j]))
        X=P+H[j]*L
        z=U[j,0]*E+U[j,1]*N
        comp=dot(z,direction(fixed-P))
        for m in range(2):
            s,v=S[m,j],V[m,j]
            down=dot(v,direction(s-station))
            out[...,m,j]=lighttime(X,s)
            towards=dot(z+W[j]*L-v,direction(s-X))
            out[...,m,j+2]=112.+warm[j]+u*(towards-comp)-d*down
    return out

def timing(a):
    # Max of two individual scores plus inverse variance weighted common shift.
    dt=a[...,None,:2]-center
    both=np.sum(dt/scale**2,axis=-1)/np.sqrt(np.sum(1/scale**2,axis=-1))
    return np.maximum(np.max(abs(dt)/scale,axis=-1),abs(both))
def slack(a):
    z=timing(a)
    e=observed-a[...,2:]
    return 1-z.max(axis=(-1,-2)),np.minimum(18-e,28+e).min(axis=(-1,-2))

def en(e,n):
    return advance(LON,LAT,np.rad2deg(np.arctan2(e,n)),1000*np.hypot(e,n))
def jac(step):
    E=np.eye(2)*step
    return ((predict(*en(*E))-predict(*en(*(-E))))/(2*step)).transpose((1,2,0))
