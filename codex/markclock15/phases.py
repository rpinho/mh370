import csv
from zipfile import ZipFile
import numpy as np
from scipy.interpolate import CubicSpline,PchipInterpolator
from bounds import U,GAP,MAXALT,cone

def paths():
    with ZipFile('boeing.zip') as z:
        for k,s in np.loadtxt('clock.csv',delimiter=',',skiprows=1):
            d=np.loadtxt(z.open('Case %02d.csv'%k),delimiter=',',skiprows=1)
            assert np.array_equal(d[:,0],np.arange(len(d)))
            yield int(k),s,d[:,1:]*[1852.,1852.,.3048]

def velocities(x,method):
    n=len(x)
    if method[0]=='w':
        w=int(method[1:])
        v=np.diff(x,axis=0) if w==1 else (x[w:]-x[:-w])/w
        k=np.arange(len(v))+w*.5
        def evaluate(t):
            return np.stack([np.interp(t,k,col) for col in v.T],axis=-1)
        return k,evaluate
    k=np.arange(n)
    curve=(PchipInterpolator if method=='pchip' else CubicSpline)(k,x)
    # Check Bernstein controls on every cubic against the height envelope.
    tangent=curve.derivative()(k)[:,2]/3.
    h=np.r_[x[:,2],x[:-1,2]+tangent[:-1],x[1:,2]-tangent[1:]]
    assert h.min()>0 and h.max()<MAXALT
    return k,curve.derivative()

def hull(samples):
    # Componentwise convex hull of quadratic Bezier velocity controls.
    mid=2*samples[:,1]-.5*(samples[:,0]+samples[:,2])
    trip=np.stack([samples[:,0],mid,samples[:,2]],1)
    return trip.min(1)-1e-7,trip.max(1)+1e-7

def envelope(x,method,split=1):
    k,fun=velocities(x,method)
    knots=np.unique(np.r_[k[k<=k[-1]-GAP],k[k>=k[0]+GAP]-GAP])
    if split>1:
        knots=np.r_[(knots[:-1,None]+np.diff(knots)[:,None]*np.arange(split)/split).ravel(),knots[-1]]
    times=np.stack((knots[:-1],(knots[:-1]+knots[1:])/2,knots[1:]),1)
    a=fun(times)
    b=fun(times+GAP)
    return times,tuple(hull(y) for y in (a,b,a-b))

def speed(iv):
    lo,hi=iv
    v=np.maximum(abs(lo),abs(hi))
    return np.hypot(v[:,0],v[:,1]),v[:,2]
def vertical(iv,g):
    lo,hi=iv
    return U*np.minimum(g['eta_min']*lo[:,2],g['eta_max']*lo[:,2]),U*np.maximum(g['eta_min']*hi[:,2],g['eta_max']*hi[:,2])

def necessary(ivs,g,mode='coherent',padding=0.,extra=0.):
    a,b,d=ivs
    h0,z0=speed(a);h1,z1=speed(b);hd,_=speed(d)
    assert max(np.hypot(h0,z0).max(),np.hypot(h1,z1).max())<400
    q0=U*g['delta']*(1+padding)*h0
    q1=U*g['delta']*(1+padding)*h1
    if mode=='coherent':
        qd=U*(g['delta']*(hd+padding*(h0+h1))+g['d_delta']*h1)
    else:
        qd=q0+q1
    p0,r0=vertical(a,g);p1,r1=vertical(b,g)
    pd,rd=vertical(d,g)
    md=g['d_bias']+U*g['d_eta']*z1+qd+2*extra
    # With a shared bias interval at the pair of epochs, allowed values of
    # beta + common startup must intersect both measurement intervals.
    out=[]
    for s0,s1,e0 in [(0.,0.,0.),(17.,130.,6.)]:
        lo=np.maximum(182-18-e0-r0-q0-extra,-2-18-r1-q1-g['d_bias']-extra)
        hi=np.minimum(182+28-p0+q0+extra,-2+28-p1+q1+g['d_bias']+extra)
        common=(np.maximum(lo,g['bias_min']+s0)<=np.minimum(hi,g['bias_max']+s1))
        difference=(rd+md+46+e0>=184)&(pd-md-46<=184)
        out.append(common&difference)
    return np.stack(out)

def nearest(T,M,ref):
    if not np.any(M): return None
    a=T[M,0];b=T[M,-1]
    s=np.maximum(a,np.minimum(b,ref))-ref
    near=s[np.argmin(abs(s))]
    return near,a.min()-ref,b.max()-ref

if __name__=='__main__':
    g=cone()
    for k,s,x in paths():
        out=[]
        for method in ('w1','w2','w4','w8','pchip','cubic'):
            t,ivs=envelope(x,method)
            ok=necessary(ivs,g).any(0)
            y=nearest(t,ok,s)
            out.append(round(y[0],2) if y else None)
        print(k,out)
