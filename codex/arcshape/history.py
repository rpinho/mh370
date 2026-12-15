from glide import *
# Observer time 00:10:59.928. Epochs from Ashton et al and earlier data audit.
from scipy.interpolate import CubicHermiteSpline
satpath=CubicHermiteSpline([-600.,0.],
    [np.array([18177500.,38051700.,440000.]),SAT],[np.array([1.60,-1.51,-81.88]),SV])
PREV=509.488
def pre(q,slope_deg=2.2,off=120):
    g=epochs(q,calibrate(q))
    g1,gd=g(0)
    plateau=slope_deg*D
    endspan=2*(g1-plateau)/gd
    assert 0<endspan<off-12
    def angle(t):
        if t>=-endspan:
            x=1+t/endspan
            return plateau+(g1-plateau)*x*x,gd*x
        x=max(0,min(1,(off+t)/12))
        return plateau*x*x*(3-2*x),plateau*6*x*(1-x)/12
    def ode(t,y):
        h,v,east,north=y
        gamma,dgamma=angle(t)
        _,_,drag=aero(q,h,v,gamma,dgamma,0)
        return [-v*m.sin(gamma),G*(m.sin(gamma)-drag),
                v*m.cos(gamma)*m.sin(q.heading*D)+q.east,v*m.cos(gamma)*m.cos(q.heading*D)+q.north]
    r=solve_ivp(ode,[0,-off],[q.h,q.tas*K,0.,0.],method='DOP853',
                atol=1e-8,rtol=1e-10,max_step=1,dense_output=True)
    h,v,e,n=r.y[:,-1]
    u=v*m.sin(q.heading*D)+q.east
    w=v*m.cos(q.heading*D)+q.north
    return h,v,e-u*(PREV-off),n-w*(PREV-off),u,w,r,angle

def previous(q,x,y,deg=2.2,off=120):
    h,v,e,n,u,w,r,angle=pre(q,deg,off)
    # Backward WGS84 integration in geographic coordinates using the same constant heading.
    x,y=follow(x,y,r,True)
    x,y=walk(x,y,np.linspace(0,-u*(PREV-off),501),np.linspace(0,-w*(PREV-off),501),np.full(501,h))
    pos=satpath(-540.072)
    vel=satpath(-540.072,nu=1)
    xyz=np.asarray(XYZ.transform(x,y,h))
    ground=np.asarray(XYZ.transform(x,y,0))
    pred=2e6*(np.linalg.norm(pos-xyz)+np.linalg.norm(pos-PERTH))/299792458.-495679
    localE=np.array([-m.sin(x*D),m.cos(x*D),0])
    localN=np.array([-m.cos(x*D)*m.sin(y*D),-m.sin(x*D)*m.sin(y*D),m.cos(y*D)])
    speed=u*localE+w*localN
    ideal=42164000*np.array([m.cos(64.5*D),m.sin(64.5*D),0])
    unit=lambda a:a/np.linalg.norm(a)
    bfo=150-38+(1646652500*(unit(pos-xyz)@(speed-vel)-unit(ideal-ground)@speed)
                 -3615152500*(unit(pos-PERTH)@vel))/299792458.
    m1=v/atmos(h)[2]
    return x,y,h,v/K,pred,bfo,m1

def walk(x,y,e,n,h,full=False):
    # Local level to WGS84. Geodetic curvature, midpoint iteration for latitude.
    yy=np.full_like(n,y*D)
    hh=(h[:-1]+h[1:])/2
    f=1/298.257223563
    e2=f*(2-f)
    for _ in range(5):
        mid=(yy[:-1]+yy[1:])/2
        w=1-e2*np.sin(mid)**2
        rn=6378137/np.sqrt(w)
        rm=rn*(1-e2)/w
        yy[1:]=y*D+np.cumsum(np.diff(n)/(rm+hh))
    xx=np.r_[x,x+np.cumsum(np.diff(e)/(rn+hh)/np.cos(mid))/D]
    if full:return xx,yy/D
    return xx[-1],yy[-1]/D

def follow(x,y,r,first=False,step=.5):
    if first: # reverse integration from first burst to assumed power loss
        ts=np.linspace(0,r.t[-1],1+int(abs(r.t[-1])/step))
        h,v,e,n=r.sol(ts)
        return walk(x,y,e,n,h)
    ts=np.r_[np.linspace(r.t[-1],DELTA,2+int((r.t[-1]-DELTA)/step)),np.linspace(DELTA,0,25)[1:]]
    h,v,chi,e,n,_=r.sol(ts)
    a,b=walk(x,y,e,n,h,True)
    return (a[-1],b[-1]),(a[-25],b[-25])

