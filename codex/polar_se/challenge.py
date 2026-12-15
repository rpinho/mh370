from field import *
from validate import controls
from prior import burst
from tests import check
from concurrent.futures import ProcessPoolExecutor
import sys
@lru_cache(None)
def base(name):
    r,fn,k,_=controls(name)
    flat=3.7*d;u=fn(0)[1];w=2*(ga0-flat)/u
    def profile(t):
        if t>=0:return fn(t)
        if t>=-w:
            x=1+t/w
            return flat+u*w*x*x/2,u*x,0.
        x=min(1.,max(0.,(120+t)/12))
        return flat*x*x*(3-2*x),flat*(x-x*x)/2,0.
    prev=integrate(initial,0,-120,profile,.05)
    return r.sol(T),prev.y[:,-1],profile,k[-1]
def solve(spec):
    name,prod,mode,engine=spec
    second,before,profile,deadline=base(name)
    start=-120 if mode=='early' else T
    seed=before if mode=='early' else second
    h0,v0,chi0,x0,y0,_=seed
    x0/=d;y0/=d
    a0=profile(start)[0];hv=v0*math.cos(a0)
    E=hv*math.sin(chi0);N=hv*math.cos(chi0);down=v0*math.sin(a0)
    static=mode in ('advection','calm')
    isa=mode in ('wind','calm','advection')
    at=met(prod)
    calm=mode=='calm'
    def wx(t,x,y,h):
        if calm:
            p,rho,s=air(h)
            return p,p/(R*rho),0.,0.
        return at(t,x,y,h)
    u0,w0=wx(start,x0,y0,h0)[2:]
    dv=0.;da=0.
    if mode in ('ground','early'):
        speed=math.hypot(E-u0,N-w0)
        v0=math.hypot(down,speed)
        chi0=math.atan2(E-u0,N-w0)
        da=math.atan2(down,speed)-a0
    else:
        E+=u0;N+=w0;dv=math.hypot(u0,w0)
    def ctrl(t):
        a,b,c=profile(t)
        if da and t<start+10:
            x=(t-start)/10
            a+=da*(1-x)**2*(1+2*x)
            b-=da*.6*x*(1-x)
        return a,b,c
    def fun(t,y,details=False):
        h,x,lat,A,B=y
        a,da1,bank=ctrl(t);s,c=math.sin(a),math.cos(a)
        p,temp,u,w=wx(t,x,lat,h)
        if isa:
            p,rho,sound=air(h)
        else:
            rho=p/(R*temp)
            sound=math.sqrt(1.4*R*temp)
        if engine=='air':
            v=A;e=math.sin(B);n=math.cos(B)
            e1=v*c*e+u;n1=v*c*n+w
        else:
            e1=A;n1=B
            e=e1-u;n=n1-w
            speed=math.hypot(e,n)
            e/=speed;n/=speed;v=speed/c
        dz=-v*s
        dx,dy=geovel(x,lat,h,e1,n1)
        if static:
            du,dw=0.,0.
        elif engine=='air':
            du,dw=at(t,x,lat,h,(dx,dy,dz))
        else:
            eps=.0002
            ue,we=at(t+eps,x+dx*eps,lat+dy*eps,h+dz*eps)[2:]
            du,dw=(ue-u)/eps,(we-w)/eps
        head=du*e+dw*n
        side=du*n-dw*e
        L=(G*c-v*da1+head*s)/math.cos(bank)
        q=.5*v*v*rho*S/M
        cl=L/q
        drag=q*(.034+.051*cl*cl)
        if details:
            mach=v/sound
            qc=p*math.expm1(3.5*math.log1p(.2*mach*mach))
            cas=340.294*math.sqrt(5*math.expm1(2./7*math.log1p(qc/101325.)))*3600/1852.
            return v,e1,n1,-dz,cas,mach,L/G,cl,u,w
        if engine=='air':
            return dz,dx,dy,G*s-drag-head*c,(L*math.sin(bank)-side)/(v*c)
        fore=L*math.cos(bank)*s-drag*c
        sideways=L*math.sin(bank)
        return dz,dx,dy,fore*e+sideways*n,fore*n-sideways*e
    y0=[h0,x0,y0,v0,chi0] if engine=='air' else [h0,x0,y0,E,N]
    def water(t,y):return y[0]
    water.terminal=True
    assert engine=='air' or not static
    r=solve_ivp(fun,[start,deadline+140],y0,method='DOP853' if engine=='air' else 'RK45',
                events=water,dense_output=True,max_step=.5 if engine=='air' else .24,
                atol=1.e-9,rtol=2e-10)
    assert r.success and len(r.t_events[0])==1
    stop=r.t[-1];h,x,y,_,_=r.y[:,-1]
    knots=np.load(name+".npz")["t"]
    ts=np.unique(np.r_[np.arange(start,stop,.05),stop,T,knots[knots<=stop],np.nextafter(deadline,np.inf) if stop>deadline else stop])
    z=np.array([fun(t,v,True) for t,v in zip(ts,r.sol(ts).T)])
    v,e1,n1,sink1,cas,mach,load,cl,u,w=z.T
    az,_,dist=g.inv(*goal,x,y)
    bearing=g.inv(*origin,*goal)[1]+180.
    dt=stop-deadline
    obs=[]
    if mode=='early':
        for t,b0,f0 in [(0,18400,182),(T,18380,-2)]:
            z1=r.sol(t);ve,east,north,sd=fun(t,z1,True)[:4]
            angle=math.atan2(sd,math.hypot(east,north))
            alt,lon,lat=z1[:3]
            vel=math.sqrt(sd*sd+east*east+north*north)
            _,bt,hz=burst(t,np.array([alt,vel,math.atan2(east,north),lon*d,lat*d,0]),angle)
            obs.extend([alt,sd/FPM,bt-b0,hz-f0])
    else:obs=['']*8
    height501=r.sol(501)[0] if stop>501 else ''
    height_end=r.sol(deadline)[0] if stop>deadline else ''
    row=dict(name=name,product=prod,mode=mode,engine=engine,start=start,target=deadline,hit=stop,dt=dt,
              dt501=stop-501,lon=x,lat=y,miss_m=dist,east_m=dist*math.sin(d*az),north_m=dist*math.cos(d*az),
              along_m=dist*math.cos((az-bearing)*d),right_m=dist*math.sin((az-bearing)*d),height501=height501,hdeadline=height_end,
              speedjump=dv,gamma_shift=da/d,initial_v=v0,initial_u=u0,initial_w=w0,
              casmax=max(cas),machmax=max(mach),minload=min(load),maxload=max(load),maxcl=max(cl),sinkfinal=sink1[-1],
              **dict(zip(['h0','sink0','bto0','bfo0','h8','sink8','bto8','bfo8'],obs)))
    print(name,prod,mode,engine,'t',round(stop,3),'miss',round(dist,1),'along',round(row['along_m'],1),'right',round(row['right_m'],1),'maxload',round(max(load),4),flush=True)
    return row
def specs():
    for name in ['steeptime2','steep2']:
        yield name,'R1','calm','air'
        for prod in ['R1','R2']:
            for mode in ['advection','wind','air','ground','early']:
                if name=='steep2' and mode in ['wind','ground']:continue
                yield name,prod,mode,'air'
                if mode!='advection':yield name,prod,mode,'ground'
if __name__=='__main__':
    check()
    with ProcessPoolExecutor(5) as pool:
        res=list(pool.map(solve,list(specs())))
    write('weather.csv',res)
