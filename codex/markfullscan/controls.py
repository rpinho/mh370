import numpy as np
from scan import aggregate,extents
from screen import kernels,disk_filter,components
from scipy import ndimage as ndi

def overlapping(n,s,o,size):
    gp=np.minimum(np.arange(0,n+4,4),n)
    x=np.arange(size)
    return (s*x[None,:]+o<gp[1:,None]+1.e-10)&(s*(x[None,:]+1)+o>gp[:-1,None]-1.e-10)

def run():
    rng=np.random.default_rng(67268)
    for j in range(4096):
        sy,sx=rng.uniform(.74,1.32,2)
        oy,ox=rng.uniform(-3,3,2)
        # Integer-aligned GP rectangles and arbitrarily translated source grids.
        exact=j%5==0
        if exact:sy=sx=1;oy=ox=0
        H,W=rng.integers(8,16,2)
        h,w=rng.integers(11,17,2)
        z=rng.choice([0,0,1,80,255,256],size=(h,w)).astype('u2')
        if j%3!=0:z=z.astype('u1')
        alt=(j%3==0)
        y=extents(H,1,0,sy,oy,exact)
        x=extents(W,1,0,sx,ox,exact)
        a=aggregate(z,y,x,alt)
        if exact:
            syx=np.arange(h)//4; sxx=np.arange(w)//4
            ry=(np.arange(len(y))[:,None]==syx)&(np.arange(h)<H)
            rx=(np.arange(len(x))[:,None]==sxx)&(np.arange(w)<W)
        else:ry=overlapping(H,sy,oy,h);rx=overlapping(W,sx,ox,w)
        yb=np.arange(len(y))*4
        xb=np.arange(len(x))*4
        fy=(yb>=oy)&(np.minimum(yb+4,H)<=oy+sy*h)
        fx=(xb>=ox)&(np.minimum(xb+4,W)<=ox+sx*w)
        # Independent all-pairs incidence matrices.
        b=np.zeros_like(a)
        for shift,val in [(0,(z>0)&(z!=256)),(2,(z!=256) if alt else (z>0))]:
            some=ry@val@rx.T
            allin=(fy[:,None]&fx)&~(ry@(~val)@rx.T)
            b|=(some.astype('u1')+2*allin.astype("u1"))<<shift
        assert np.array_equal(a,b),(j,a,b)
    # Compare symmetric footprint to direct minimum tests on random maps.
    reject,test=kernels(.00005414364467,.0000450804)
    for j in range(10):
        zz=rng.random((69,62))>.02
        for ker,edge in [(reject,1),(test,0)]:
            assert np.array_equal(disk_filter(zz,ker,edge),ndi.binary_erosion(zz,structure=ker,border_value=edge))
    # Place known 120 m disks at random subcell offsets. Treat any
    # exterior part of a tile as occupied. Necessary test must retain it.
    yy,xx=np.mgrid[-12:13,-12:13]
    ty,tx=np.nonzero(reject);ty-=len(reject)//2;tx-=len(reject)//2
    wy,wx=np.nonzero(test);wy-=len(test)//2;wx-=len(test)//2
    for _ in range(4096):
        x,y=rng.uniform(-.5,.5,2)
        fill=np.hypot((abs(xx-x)+.5)*20,(abs(yy-y)+.5)*20)>120
        assert not fill[ty+12,tx+12].any()
        big=np.hypot((abs(xx-x)+.5)*20,(abs(yy-y)+.5)*20)>190
        assert not big[wy+12,wx+12].any()
        small=np.hypot((abs(xx-x)+.5)*20,(abs(yy-y)+.5)*20)>65
        assert small[ty+12,tx+12].any()
        mixed=rng.permutation(fill.ravel()).reshape(fill.shape)
        assert mixed[ty+12,tx+12].any()
    # Regression for a single ambiguous bridge.
    z=np.zeros((30,30),'?');z[6:24,6:24]=1
    z[:6,15]=1
    inner,outer=components(z,~z)
    assert inner[12,12]==inner[0,15] and inner[12,12]>0
    z[3,15]=0
    closed=~z
    closed[3,15]=0
    inner,outer=components(z,closed)
    assert inner[12,12]!=inner[0,15] and outer[12,12]==outer[0,15]
    print('passed 4096 independent source overlaps, 4096 injections, 4096 large and 4096 small disks, 4096 scrambled controls')
if __name__=='__main__':run()
