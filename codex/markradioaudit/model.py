import numpy as np
from scipy.interpolate import CubicHermiteSpline,CubicSpline,PchipInterpolator
import csv,zipfile
from pathlib import Path
from pyproj import Geod
from functools import lru_cache
src=Path('../../markradio15/src')
def read(name):return list(csv.DictReader(open(src/(name+'.csv'))))
def save(name,fields,output):
    with open(name+'.csv','w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(fields.split())
        for row in output:w.writerow([round(float(e),8) if isinstance(e,(float,np.floating)) else e for e in row])
pts={int(r['component']):(float(r['test_lon']),float(r['test_lat']))for r in read('primary_refined') if r['has_disk']=='yes'}
ref={int(float(r['case'])):float(r['reference_s'])for r in read('clock')}
ephem=['linear','hermite']
methods=['s1','s2','s4','cub','pch']
C=299792458.
ku,kd=1646652500./C,3615152500./C
delay=8.027
g=Geod(ellps='WGS84')
R=6300000.
D=35000000.
ideal=np.array([np.cos(np.deg2rad(64.5)),np.sin(np.deg2rad(64.5)),0.])*42164000.
ground=np.array([-2368800.,4881100.,-3342000.])
def size(a):return np.linalg.norm(a,axis=-1)
def hat(x):return x/size(x)[...,None]
def dot(a,b):return np.sum(a*b,axis=-1)
@lru_cache(None)
def satellite(ep,i):
    P=np.array([[18177500.,38051700.,440000.],[18178400.,38050800.,390500.]])
    V=np.array([[1.6,-1.51,-81.88],[1.50,-1.58,-83.21]])
    t=-30.584+i*delay
    H=CubicHermiteSpline([-600.,0.],P,V)
    if ep=='linear':return P[1]+t*V[1],V[1]
    return H(t),H(t,1)
def local(x,y):
    a,b=np.deg2rad(x),np.deg2rad(y)
    z=np.sin(b)
    up=np.stack([np.cos(b)*np.cos(a),np.cos(b)*np.sin(a),z],-1)
    e=np.stack([-np.sin(a),np.cos(a),a*0],-1)
    north=np.cross(up,e)
    f=1/298.257223563
    e2=f*(2-f)
    xyz=up*(6378137./np.sqrt(1-e2*z*z))[...,None]
    xyz[...,2]*=1-e2
    return xyz,np.stack([e,north,up],-2)
def link(ep,i,x,y,h):
    P,V=satellite(ep,i)
    xyz,B=local(x,y)
    ray=P-xyz-B[...,2,:]*np.asarray(h)[...,None]
    timing=2e6*(size(ray)+size(P-ground))/C-495679
    base=112-ku*dot(hat(ray),V)-kd*dot(hat(P-ground),V)
    coeff=ku*dot(B,(hat(ray)-hat(ideal-xyz))[...,None,:])
    coeff[...,2]=ku*dot(B[...,2,:],hat(ray))
    return timing,base,coeff
@lru_cache(None)
def data(k):
    with zipfile.ZipFile(src/'boeing.zip') as z:
        a=np.loadtxt(z.open(f'Case {k:02d}.csv'),delimiter=',',skiprows=1)
    assert np.array_equal(a[:,0],np.arange(len(a)))
    p=a[:,1:]*[1852.,1852.,.3048]
    p[:,:2]-=p[-1,:2]
    return p
@lru_cache(None)
def curve(k,m):
    p=data(k)
    u=np.arange(len(p))
    if m[0]=='s':
        w=int(m[-1])
        def f(t):return np.stack([np.interp(t,u,x)for x in p.T],-1)
        return f,lambda t:(f(t+w/2)-f(t-w/2))/w,w/2
    H=(CubicSpline if m=='cub'else PchipInterpolator)(u,p)
    return H,H.derivative(),0
def grids(k,m,clock=60):
    f,v,w=curve(k,m)
    t0=max(w,ref[k]-clock)
    t1=min(len(data(k))-1-w-delay,ref[k]+clock)
    assert t0<t1
    shifts=[0,w]
    knots=np.arange(len(data(k)))[:,None]+np.array([j-s for j in shifts for s in [0,delay]])
    cuts=np.unique(np.r_[t0,knots[(knots>t0)&(knots<t1)],t1])
    t=np.c_[cuts[:-1],cuts[1:]]
    u=np.array([0.,1/3,2/3,1.])
    q=t[:,:1]*(1-u)+t[:,1:]*u
    M=np.column_stack([(1-u)**3,3*u*(1-u)**2,3*(1-u)*u*u,u**3])
    def bez(F):return np.einsum('ab,ibc->iac',np.linalg.inv(M),F)
    # Separate cubic hulls for position, velocity from third-point evaluations.
    return t,np.stack([bez(f(q+i*delay))for i in [0,1]],1),np.stack([bez(v(q+i*delay))for i in [0,1]],1)
def vec(angle,sign,q):
    a=np.deg2rad(angle)
    x,y,z=np.moveaxis(q,-1,0)
    x=x*sign
    return np.stack(np.broadcast_arrays(x*np.cos(a)+y*np.sin(a),y*np.cos(a)-x*np.sin(a),z),axis=-1)
def direct(ep,i,origin,Q,W):
    x,y=origin
    e,n,h=np.moveaxis(Q,-1,0)
    x,y,_=g.fwd(*np.broadcast_arrays(x,y,np.rad2deg(np.arctan2(e,n)),np.hypot(e,n)))
    t,b,c=link(ep,i,x,y,h)
    return t,b+dot(c,W)
def exact(ep,i,site,Q,W):
    # Independent Cartesian calculation for all endpoint checks.
    x,y,h=site
    P,V=satellite(ep,i)
    xyz,B=local(x,y)
    ray=P-xyz-h[...,None]*B[...,2,:]
    vel=np.einsum('...i,...ij->...j',W,B)
    velH=np.einsum('...i,...ij->...j',W[...,:2],B[...,:2,:])
    freq=112+ku*(dot(vel-V,hat(ray))-dot(velH,hat(ideal-xyz)))-kd*dot(V,hat(P-ground))
    return (size(ray)+size(P-ground))*2e6/C-495679,freq
