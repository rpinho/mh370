from dynam import *
from scipy.interpolate import CubicHermiteSpline,PPoly
from gates import run
from scipy.integrate import quad
def controls(name):
    F,p,r=fixed()
    a0=p(C)[0]
    if name=='parent':
        row=json.load(open('input.json'))[-1]
        time=np.r_[C,row['t']]
        ang=np.r_[a0/d,row['x'][:-1]]
        fn=CubicHermiteSpline(time,ang*d,np.zeros_like(time),extrapolate=False)
        start=row['t'][0];hold=row['x'][-1]
        def bank(t):
            z=max(0.,min(1.,(t-start)/12.,(start+24+hold-t)/12.))
            return 15*d*(1-math.cos(np.pi*z))
        roll_rate=15*np.pi/12.
    else:
        z=np.load(name+'.npz')
        time=z['t']
        rate=z['U'][0]*d
        assert time[0]==C and abs(rate[0])<1e-10 and abs(z['U'][1,0])<1e-10
        fn=PPoly(np.array([np.diff(rate)/np.diff(time)*.5,rate[:-1],np.zeros(len(rate)-1)]),time)
        fn.c[2,:]=a0+np.r_[0,np.cumsum((rate[1:]+rate[:-1])*.5*np.diff(time))][:-1]
        assert np.max(abs(fn(time)/d-z['X'][5]*10))<1e-6
        if name.startswith('fixed'):
            def bank(t):return 15*d*(1-math.cos(np.pi*min(2.,max(0.,(t-C-10.)/12.))))
            roll_rate=15*np.pi/12.
        else:
            ba=z['U'][1]*30
            def bank(t):return d*np.interp(t,time,ba)
            roll_rate=max(abs(np.diff(ba)/np.diff(time)))
    ratefn=fn.derivative()
    def profile(t):
        if t<C:return p(t)
        if t>time[-1]:return float(fn(time[-1])),0.,bank(t)
        return float(fn(t)),float(ratefn(t)),bank(t)
    return r,profile,time,roll_rate

def report(name,step,verbose=False):
    early,profile,t,roll=controls(name)
    end=t[-1]
    sol=integrate(early.y[:,-1],C,end+.25,profile,step)
    assert len(sol.t_events[0])==1
    stop=sol.t[-1]
    ts=np.unique(np.r_[np.linspace(0,stop,1+int(stop/.05)),t[t<stop],T])
    data=np.concatenate([early.sol(ts[ts<C]),sol.sol(ts[ts>=C])],axis=1)
    angles=[profile(v) for v in ts]
    metrics=np.array([evalstate(y,*a)[1] for y,a in zip(data.T,angles)])
    load,lift,mach,cas=metrics.T
    gamma,rate,bank=np.array(angles).T/d
    locend=loc(data[:,-1])
    geog=distance(locend,goal)
    along=0.
    if name.startswith('straight'):
        tr=ts[ts>=C];h,v=data[:2,ts>=C]
        progress=np.trapezoid(v*np.cos(gamma[ts>=C]*d)/(1+h/6400000.),tr)
        along=distance(loc(early.y[:,-1]),goal)-progress
        geog=0.
    errors=max(abs(energy(data)-energy(initial)))
    row=dict(name=name,step=step,nominal=end,hit=stop,delta_time=stop-end,miss_m=geog,relaxed_gap=along,
             lon=locend[0],lat=locend[1],loadmin=min(load),loadmax=max(load),clmax=max(lift),machmax=max(mach),
             casmax=max(cas),bankmax=max(abs(bank)),rollmax=roll,anglemin=min(gamma),anglemax=max(gamma),
             tasfinal=data[1,-1],sinkfinal=data[1,-1]*np.sin(gamma[-1]*d),h10=sol.sol(stop-10)[0],energy_residual=errors)
    print(name,step,'dt',stop-end,'gap',geog+along,'angle',min(gamma),'load',max(load),'cas',max(cas),'10s',row['h10'],flush=True)
    return row
if __name__=='__main__':
    import sys
    run()
    for name in sys.argv[1:]:
        a=report(name,.2)
        b=report(name,.05)
        write(name+'.csv',[a,b])
