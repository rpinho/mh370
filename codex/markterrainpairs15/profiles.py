"""Coordinates are fractional row, column of DEM sample centers. z is elevation."""
import numpy as np
from scipy.ndimage import map_coordinates

def corners(z,p):
    i,j = np.moveaxis(np.floor(p).astype(np.int32),-1,0)
    assert i.min()>=0 and j.min()>=0 and i.max()+1<z.shape[0] and j.max()+1<z.shape[1]
    return i,j,z[i,j],z[i+1,j],z[i,j+1],z[i+1,j+1]

def height(z,p,method=0):
    if method==0:
        return map_coordinates(z,np.moveaxis(p,-1,0),order=1,prefilter=False,cval=np.nan)
    i,j,a,b,c,d=corners(z,p)
    r=p[...,0]-i
    s=p[...,1]-j
    if method==2:
        s=1-s
        a,b,c,d=c,d,a,b
    return np.where(r>=s,a*(1-r)+b*(r-s)+d*s,a*(1-s)+c*(s-r)+d*r)

def dense(z,p,q,method=0,n=1024):
    f=np.linspace(0.,1.,n+1)
    points=p[...,None,:]+(q-p)[...,None,:]*f[:,None]
    y=height(z,points,method)
    return np.maximum(0,((y[...,1:]-y[...,:1])/f[1:]).max(axis=-1)+y[...,0]-y[...,-1])

def critical(z,p,q):
    """Supremum over every subpixel point of the piecewise bilinear surface."""
    assert p.ndim==2 and p.shape==q.shape and p.shape[1]==2
    delta=q-p
    # Each ray changes bilinear patch at integral row or column.
    splits=[np.zeros((len(p),1)), np.ones((len(p),1))]
    for k in (0,1):
        v=delta[:,k:k+1]
        lo=np.floor(np.minimum(p[:,k:k+1],q[:,k:k+1]))
        lines=lo+np.arange(1,1+int(np.ceil(abs(v).max())))
        f=(lines-p[:,k:k+1])/np.where(v==0,1,v)
        splits.append(np.where((v!=0)&(f>0)&(f<1),f,1.))
    t=np.sort(np.concatenate(splits,axis=1),axis=1)
    l,r=t[:,:-1],t[:,1:]
    center=p[:,None,:]+delta[:,None,:]*((l+r)*.5)[...,None]
    i,j,a,b,c,d=corners(z,center)
    u,v=p[:,0:1]-i,p[:,1:]-j
    m,n=delta[:,0:1],delta[:,1:]
    # z(f) = C + D*f + E*f^2 where C is extrapolated from each patch.
    xy=a+d-b-c
    C=a+(b-a)*u+(c-a)*v+xy*u*v
    D=(b-a)*m+(c-a)*n+xy*(u*n+v*m)
    E=xy*m*n
    start=C[:,:1]
    B=C-start
    end=height(z,q)[:,None]
    # Maximize B/f + D + E*f + start - end.
    # The left limit at zero is finite because B vanishes in the first patch.
    left=B/np.where(l==0,1.,l)+E*l
    right=B/r+E*r
    edge=np.maximum(left,right)
    inside=(B<0)&(E<0)&(B<E*l*l)&(B>E*r*r)
    peak=-2*np.sqrt(np.maximum(0,B*E))
    scores=np.where(inside,peak,edge)+D+start-end
    return np.maximum(0,np.max(np.where(l<r,scores,0),axis=1))

def relief(z,p,metres):
    """Native sample max - min in a 500 m ground disc. Entire support required."""
    offset=np.indices((11,11)).reshape(2,-1).T-5
    a=np.rint(p).astype(int)[:,None,:]+offset
    inside=np.sum(((a-p[:,None,:])*metres)**2,axis=-1)<=500**2
    assert (metres>115).all()
    h=z[a[...,0],a[...,1]]
    return np.max(np.where(inside,h,-np.inf),axis=1)-np.min(np.where(inside,h,np.inf),axis=1)
