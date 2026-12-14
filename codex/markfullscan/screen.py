import numpy as np
import scipy.ndimage as ndi
from scan import Q
# WGS84 local length scale bounds for -32 to -36, expanded beyond the
# 120 m neighborhood of the complete study domain. Units are m/deg.
def kernels(dx,dy):
    # Coarse cells are at most Q native GP cells per side. Add .01 m to
    # each upper scale so any numerical expansion at boundaries is harmless.
    ux,uy=dx*Q*95000+.01,dy*Q*112000+.01
    lx,ly=dx*Q*89000,dy*Q*109000
    g=int(np.ceil(120/min(lx,ly)))+1
    y,x=np.abs(np.mgrid[-g:g+1,-g:g+1])
    # Far corner to opposite far corner, for necessary exclusion.
    reject=np.hypot((x+1)*ux,(y+1)*uy)<119.99
    # Center to nearest point of a tile, for sufficient witness.
    test=np.hypot(np.maximum(x-.5,0)*lx,np.maximum(y-.5,0)*ly)<=120.01
    assert (reject<=test).all()
    return reject,test

def disk_filter(blank,kernel,edge):
    # Rowwise horizontal minima, aggregated over equal offsets in y.
    out=blank.copy()
    r=len(kernel)//2
    for y in range(r+1):
        width=int(kernel[r+y].sum())
        if not width:continue
        t=ndi.minimum_filter1d(blank.view('u1'),width,axis=1,mode='constant',cval=edge).view(bool)
        if y==0:out&=t
        else:
            out[y:]&=t[:-y]
            out[:-y]&=t[y:]
            if not edge:out[:y]=False;out[-y:]=False
    return out

def components(blank,full):
    inner,n=ndi.label(blank)
    outer,m=ndi.label(~full,structure=np.ones((3,3)))
    return inner,outer
