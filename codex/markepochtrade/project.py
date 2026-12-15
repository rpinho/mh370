# Pinned markkinbound geodesic integrator, retaining the transported tangent.
from upper import *
from radio import *
from envelope import drate
from functools import lru_cache
def frame_end(rows,end,i,y):
    lon=R('92.4070625')*R.pi()/180;lat=R('-35.8235625')*R.pi()/180
    az=R.pi()*145/180
    def turn(x,y):
        return [x*az.cos()+y*az.sin(),y*az.cos()-x*az.sin()]
    cols=[[a[k] for a in rows] for k in (1,2)]
    pv=[pchip(col,i,y) for col in cols]
    motion=turn(*[a[1] for a in pv])
    dr=turn(*[v[0]-R(c[-1])*1852-d for c,v,d in zip(cols,pv,end)])
    up=[lon.cos()*lat.cos(),lon.sin()*lat.cos(),lat.sin()]
    east=[-lon.sin(),lon.cos(),R(0)]
    north=cross(up,east)
    U=unit(add(mul(dr[0],east),mul(dr[1],north)))
    a=6378137
    f=1/R('298.257223563')
    D=[R(1),R(1),1/(1-f)**2]
    N=a/(1-f*(2-f)*lat.sin()**2).sqrt()
    X=[N*v/d for v,d in zip(up,D)]
    def diag(x):return [v*d for v,d in zip(x,D)]
    assert norm(dr)<100000 and D[2]<R('1.01') and (1-f)*a>6350000
    n=768
    ds=norm(dr)/n
    j=R('2e-13')
    eps=[radius(ds**3*j/6)]*3;eta=[radius(ds**2*j/2)]*3
    for _ in range(n):
        w=diag(X)
        acc=mul(-dot(U,diag(U))/dot(w,w),w)
        X=add(add(X,mul(ds,U)),add(mul(ds**2/2,acc),eps))
        U=add(add(U,mul(ds,acc)),eta)
    up=unit(diag(X))
    east=unit([-X[1],X[0],R(0)])
    north=cross(up,east)
    return X,up,east,north,U,dr,diag

def frames(i,y,h):
    X,up,east,north,U,dr,diag=frame_end(H0,end,i,y)
    x,z=unit(dr)
    L=norm(dr)
    # WGS84 transverse Jacobi factor is at most one.
    eps=(R('1.01')*L/6350000)**2/6
    factor=1-eps/2+radius(eps/2)
    W=mul(factor,cross(up,U))
    surface=[sub(mul(x,U),mul(z,W)),add(mul(z,U),mul(x,W))]
    def normal_velocity(a):
        v=diag(a)
        return mul(1/norm(diag(X)),sub(v,mul(dot(v,up),up)))
    alt=[add(a,mul(h,normal_velocity(a))) for a in surface]
    return X,up,{'chart':[east,north],'surface':surface,'altitude':alt}

@lru_cache(None)
def cell(l,r):
    # U coefficients by endpoint, in each velocity frame.
    C=[];U={m:[Q(0),Q(0)] for m in ['chart','surface','altitude']}
    for k,ep in enumerate(['hermite','linear']):
        sign=1-2*k
        i=int(l+delay*k)
        a,b=l+delay*k-i,r+delay*k-i
        assert 0<=a<b<=1
        y=arb((a+b)/2)+radius(arb((b-a)/2))
        assert H[i+1]-H[i]+Q('0.3048')+3<0
        h=arb(H[i])+arb(H[i+1]-H[i])*y+radius(R('.9024'))
        X,up,bases=frames(i,y,h)
        f,c=radio(X,up,[R(0)]*3,h,k,ep)
        C.append(round_down(sign*c))
        S,_=satellite(R('-30.584')+R('8.027')*k,ep)
        az=R('64.5')*R.pi()/180
        ideal=mul(42164000,[az.cos(),az.sin(),R(0)])
        diff=sub(unit(sub(S,add(X,mul(h,up)))),unit(sub(ideal,X)))
        left,right,mid=[drate(i,arb(q)) for q in (a,b,(a+b)/2)]
        defect=sub(mid,mul(R('.5'),add(left,right)))
        for mode,basis in bases.items():
            coeff=[sign*R(1646652500)/299792458*dot(diff,x) for x in basis]
            bend=max(Q(0),round_up(dot(coeff,defect)))
            for j,v in enumerate([left,right]):
                U[mode][j]+=round_up(sign*f+dot(coeff,v))+bend
    return C,U
