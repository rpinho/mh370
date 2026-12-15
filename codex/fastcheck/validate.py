"""Test low terminal paths against prior pings. The 23:14 call is withheld from the fits."""
from signals import *
import earlier as early
from scipy.optimize import least_squares
def read():
    for tag in ('examples','relocated'):
        with open(Path(__file__).parent/f'{tag}.csv') as f:
            for row in csv.DictReader(f):
                yield row['site'],{k:float(v) for k,v in row.items() if k!='site'}
dt,fobs=np.loadtxt(ROOT/'dynamics'/'c6.csv',delimiter=',',skiprows=1).T
calls=4*3600+14*60+dt
times=np.r_[early.T,calls]
lag=18659.928-times
def earlier(z,course,cruise,change=0.,duration=900.,step=10.):
    t=np.unique(np.r_[np.arange(0.,lag[0],step),lag,duration])
    def profile(s):
        frac=np.minimum(1.,s/duration)
        u=frac*frac*(3-2*frac)
        hd=(z['pre_heading_deg']+(course-z['pre_heading_deg'])*u)*D
        h=z['pre_h_m']+(11000.-z['pre_h_m'])*u
        kd=z['pre_tas_kt']+(cruise-z['pre_tas_kt'])*u+change*np.maximum(0,s-duration)/(lag[0]-duration)
        w=(11000.-z['pre_h_m'])*6*frac*(1-frac)/duration
        return hd,h,kd*K,w
    head,h,speed,sink=profile(t)
    hm,_,vm,wm=profile(.5*(t[1:]+t[:-1]))
    d=-np.sqrt(vm*vm-wm*wm)*np.diff(t)
    e=np.r_[0,np.cumsum(d*np.sin(hm))]
    n=np.r_[0,np.cumsum(d*np.cos(hm))]
    x,y=walk(z['pre_lon'],z['pre_lat'],e,n,h,True)
    j=np.searchsorted(t,lag)
    x,y=x[j],y[j]
    hobs=h[j]
    vel=speed[j]
    psi=head[j]
    assert np.all(sink[j]==0.)
    sat=early.ephem(times)
    sv=early.ephem(times,nu=1)
    pos=np.stack(XYZ.transform(x,y,hobs),axis=-1)
    ground=np.stack(XYZ.transform(x,y,np.zeros_like(x)),axis=-1)
    east=np.stack([-np.sin(x*D),np.cos(x*D),np.zeros_like(x)],axis=-1)
    north=np.cross(early.unit(pos-ground),east)
    v=(np.sin(psi)[:,None]*east+np.cos(psi)[:,None]*north)*vel[:,None]
    bt=(early.norm(sat-PERTH)+early.norm(sat-pos))*2e6/299792458.-495679
    correction=np.r_[-1.,-1.,-18.,-29.,np.full_like(calls,-33.)]
    bf=150+correction+((1646652500*(early.dot(early.unit(sat-pos),v-sv)-early.dot(early.unit(early.ideal-ground),v))
            -3615152500*early.dot(early.unit(sat-PERTH),sv))/299792458.)
    return bt[:4]-early.BTO,bf[:4]-early.BFO,bf[4:]-fobs,x,y,t,h,speed,head,sink
def check(name,z,mode,duration=900.):
    def decode(x):
        return [x[0],x[1],np.clip(x[1]+x[2],395,485)-x[1] if len(x)>2 else 0.]
    n=3 if mode=='trend' else 2
    def fit(a):
        return least_squares(lambda x:earlier(z,*decode(x),duration=duration)[0],
              [a,470.,0.][:n],bounds=([150.,395.,-30.][:n],[210.,485.,30.][:n]),xtol=1e-9,diff_step=1e-5)
    best=min([fit(a) for a in [160,180,200]],key=lambda r:r.cost)
    pars=decode(best.x)
    b,f,c,x,y,t,h,v,hd,w=earlier(z,*pars,duration=duration,step=2.)
    assert np.max(abs(b-best.fun))<.02
    # Kinematic interpolation first, mechanical checks only for the resulting fit.
    cals=np.array([cas(h1,v1) for h1,v1 in zip(h,v)])
    mach=np.array([v1/atmos(h1)[2] for h1,v1 in zip(h,v)])
    # Forward rates are the negatives of derivatives in lookback time
    gamma=np.arcsin(w/v)
    dg=-np.gradient(gamma,t)
    dpsi=-np.gradient(hd,t)
    dv=-np.gradient(v,t)
    nvert=np.cos(gamma)-v/G*dg
    bank=np.arctan2(dpsi*v*np.cos(gamma)/G,nvert)
    q=Model()
    lift,cl,drag=np.array([aero(q,*pars0) for pars0 in zip(h,v,gamma,dg,bank)]).T
    thrust=drag+dv/G-np.sin(gamma)
    out=dict(site=name,mode=mode,transition_s=duration,course=pars[0],cruise_kt=pars[1],initial_kt=pars[1]+pars[2],
      x1941=x[0],y1941=y[0],t_rms_us=np.sqrt(np.mean(b*b)),t_max_us=max(abs(b)),f_rms_Hz=np.sqrt(np.mean(f*f)),
      f_max_Hz=max(abs(f)),holdout_mean_diff_Hz=c.mean(),max_KCAS=cals.max(),max_M=mach.max(),
      max_CL=cl.max(),max_bank_deg=np.max(abs(bank))/D,min_thrust_W=thrust.min(),max_thrust_W=thrust.max())
    out.update({f'{k}{hr}':v0 for k,data in [('t',b),('f',f)] for hr,v0 in zip([1941,2041,2141,2241],data)})
    return out
if __name__=='__main__':
    rows=[]
    for name,z in read():
        for mode in ['constant','trend']:
            for duration in ([600.,900.,1200.] if name in 'AB' else [900.]):
                r=check(name,z,mode,duration)
                rows.append(r)
                print(name,mode,*np.round([r[k] for k in ('transition_s','course','cruise_kt','initial_kt','t_rms_us','t_max_us','f_rms_Hz','holdout_mean_diff_Hz','max_KCAS','max_M','min_thrust_W')],3))
        save('earlier',rows)
