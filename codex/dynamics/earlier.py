"""Frozen terminal profiles continued backwards through the four preceding regular BTOs."""
from solve import *
from scipy.optimize import least_squares
from scipy.interpolate import CubicHermiteSpline
T=np.array([2462.906,6064.904,9686.905,13281.906])
BTO=np.array([11500,11740,12780,14540])
BFO=np.array([111,141,168,204])
ref=np.array([2400,6000,9600,13200,18600,19200])
pos=np.array([[18145100,38067000,1206300],[18152100,38064000,1159700],[18159500,38061300,1033800],
              [18167200,38058300,837200],[18177500,38051700,440000],[18178400,38050800,390500]])
vel=np.array([[1.89,-.92,-1.48],[2,-.77,-24.22],[2.12,-.76,-45.31],
              [2.11,-.96,-63.31],[1.6,-1.51,-81.88],[1.5,-1.58,-83.21]])
ephem=CubicHermiteSpline(ref,pos,vel)
S=ephem(T)
V=ephem(T,nu=1)
ideal=42164000*np.array([m.cos(64.5*D),m.sin(64.5*D),0])
back=18659.928-T
def norm(x):return np.linalg.norm(x,axis=1)
def unit(x):return x/norm(x)[:,None]
def dot(a,b):return (a*b).sum(axis=1)

def prior(q,name,landing,first):
    x,y,h,kt,bt,bf,mach=previous(q,*first,3.7)
    return dict(name=name,landing_lon=landing[0],landing_lat=landing[1],first_lon=first[0],first_lat=first[1],
                x=x,y=y,h=h,kt=kt,t0011=bt-18040,f0011=bf-252)
def dataset():
    q=Model()
    with open('witness.csv') as f:rows=list(csv.DictReader(f))
    pts=[prior(q,r['site'],SITES[r['site']],(float(r['first_lon']),float(r['first_lat']))) for r in rows]
    hold=float(rows[0]['hold_s'])
    r=simulate(q,hold,step=1)
    ts=np.unique(np.r_[np.arange(0,r.t[-1],.5),DELTA,r.t[-1]])
    h,v,azi,e,n,_=r.sol(ts)
    for y in np.linspace(-33,-36,11):
        xx,yy=walk(0,y,e,n,h,True)
        j=np.searchsorted(ts,DELTA)
        def residual(x):
            return (bto(x,y,q.h,0)-18400)/63**2+(bto(x+xx[j],yy[j],h[j],DELTA)-18380)/43**2
        x=brentq(residual,85,100)
        pts.append(prior(q,'control_'+format(-y,'.1f'),(x+xx[-1],yy[-1]),(x,y)))
    return pts

def prediction(z,course,speed,early,step=10):
    # Straight true headings. Interpolate speed linearly outside the final transition.
    times=np.unique(np.r_[np.arange(0.,back[0],step),back,900])
    def profile(t):
        p=np.minimum(1,t/900.)
        u=p*p*(3-2*p)
        kd=z['kt']+(speed-z['kt'])*u+(early-speed)*np.maximum(0,t-900)/(back[0]-900)
        return (180+(course-180)*u)*D,kd*K
    tmid=.5*(times[1:]+times[:-1])
    a,s=profile(tmid)
    v=-s*np.diff(times)
    e=np.r_[0,np.cumsum(v*np.sin(a))]
    n=np.r_[0,np.cumsum(v*np.cos(a))]
    h=np.full(4,z['h'])
    X,Y=walk(z['x'],z['y'],e,n,np.full_like(n,z['h']),True)
    j=np.searchsorted(times,back)
    x,y=X[j],Y[j]
    rx=np.stack(XYZ.transform(x,y,h),axis=-1)
    ground=np.stack(XYZ.transform(x,y,np.zeros(4)),axis=-1)
    bto=(norm(S-PERTH)+norm(S-rx))*2e6/299792458.-495679
    a,s=profile(back)
    east=np.stack([-np.sin(x*D),np.cos(x*D),np.zeros(4)],axis=-1)
    north=np.cross(unit(rx-ground),east)
    vv=(np.sin(a)[:,None]*east+np.cos(a)[:,None]*north)*s[:,None]
    bfo=150+np.array([-1,-1,-18,-29])+(1646652500*(dot(unit(S-rx),vv-V)-dot(unit(ideal-ground),vv))
                 -3615152500*dot(unit(S-PERTH),V))/299792458.
    return bto-BTO,bfo-BFO,x,y

def evaluate(z,mode):
    if mode=='fixed':
        pars=(180,z['kt'],z['kt'])
    else:
        def decode(p):
            if mode=='constant':return p[0],p[1],p[1]
            return p[0],p[1],np.clip(p[1]+p[2],395,485)
        def loss(p):return prediction(z,*decode(p))[0]
        length=2 if mode=='constant' else 3
        def solve(a):
            return least_squares(loss,[a,470,0][:length],bounds=([150,395,-30][:length],[210,485,30][:length]),
                diff_step=1e-5,xtol=1e-10,ftol=1e-10)
        result=min(map(solve,[160,180,200]),key=lambda r:r.cost)
        pars=decode(result.x)
    t,f,x,y=prediction(z,*pars)
    fine=prediction(z,*pars,step=2)
    assert max(abs(t-fine[0]))<.02 and max(abs(f-fine[1]))<.005
    return {**z,'mode':mode,'course':pars[0],'late_kt':pars[1],'early_kt':pars[2],
            'x1941':x[0],'y1941':y[0],'t_rms':np.sqrt(np.mean(t*t)),'t_max':np.max(abs(t)),
            'f_rms':np.sqrt(np.mean(f*f)),'f_max':np.max(abs(f)),
            **{f'{k}{hr}':u for k,d in [('t',t),('f',f)] for hr,u in zip([1941,2041,2141,2241],d)}}
if __name__=='__main__':
    pts=dataset()
    rows=[]
    for mode in ['fixed','constant','trend']:
        for z in pts:
            r=evaluate(z,mode)
            rows.append(r)
            print(mode,r['name'],np.round([r[k] for k in ('course','late_kt','early_kt','t_rms','t_max','f_rms','f_max')],1),flush=True)
        csvout('earlier.csv',rows)
