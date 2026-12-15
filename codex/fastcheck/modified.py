"""Kinematic correction only. Verify that repairing all three signal pairs leaves a physical contradiction."""
from signals import *
from scipy.optimize import root,minimize_scalar,brentq
def model(p,site,rate=3.):
    x,y,hold,w1,w2,pre=p
    head=225
    v=473*K
    vx=v*m.sin(head*D);vy=v*m.cos(head*D)
    h=10000.
    # Preceding compensated course turns over 60 s, ends 10 s before first burst.
    # A smooth initial increase in descent over the last 30 s precedes the first burst.
    ts=np.linspace(-PREV,0.,2049)
    def smooth(x):
        x=np.clip(x,0.,1.)
        return x*x*(3-2*x)
    u=np.clip((ts+30.)/30.,0.,1.)
    prior_h=h+w1*30*(.5-u**3+.5*u**4)
    tmid=.5*(ts[1:]+ts[:-1])
    prior_heading=(pre+(head-pre)*smooth((tmid+70)/60))*D
    e=np.r_[0,np.cumsum(v*np.diff(ts)*np.sin(prior_heading))]
    n=np.r_[0,np.cumsum(v*np.diff(ts)*np.cos(prior_heading))]
    lon,lat=walk(x,y,e[::-1],n[::-1],prior_h[::-1])
    before=obs(-PREV,lon,lat,prior_h[0],v*m.sin(pre*D),v*m.cos(pre*D),0)
    t1=obs(0,x,y,h,vx,vy,w1)
    tb=np.linspace(0,DELTA,101)
    heights=h-w1*tb-.5*(w2-w1)*tb**2/DELTA
    x2,y2=walk(x,y,tb*vx,tb*vy,heights)
    t2=obs(DELTA,x2,y2,heights[-1],vx,vy,w2)
    # Rectangular turn rate as in frontier. Vertical trajectory after the
    # burst ramps linearly between two rates so that h(88)=0.
    tt=np.unique(np.r_[np.linspace(0,88.,881),hold])
    course=(head+rate*np.minimum(tt,hold))*D
    h3=heights[-1]
    w3=2*h3/88-w2
    hh=h3-w2*tt-.5*(w3-w2)*tt*tt/88.
    pos=np.r_[0+0j,np.cumsum(v*np.diff(tt)*np.exp(1j*.5*(course[:-1]+course[1:])))]
    xe,ye=walk(x2,y2,pos.imag,pos.real,hh)
    weights=1./np.square([63,43])
    z=weights@np.array([t1[0]-18400,t2[0]-18380])/np.sqrt(weights.sum())
    errors=np.array([(xe-site[0])*10000,(ye-site[1])*10000,10*(z+1),t1[1]-182,t2[1]+2,before[0]-18040])
    return errors,dict(lon=x,lat=y,hold_s=hold,pre_heading=pre,pre_lon=lon,pre_lat=lat,pre_h_m=prior_h[0],
        pre_BTO_us=before[0],pre_BFO_Hz=before[1],t1_us=t1[0],t2_us=t2[0],z=z,f1_Hz=t1[1],f2_Hz=t2[1],
        w1_fpm=w1/FPM,w2_fpm=w2/FPM,h2_m=h3,w3_fpm=w3/FPM,peak_pre_turn_rate=1.5*(head-pre)/60.,
        pre_M=v/atmos(prior_h[0])[2],turn_endpoint_cas=cas(0,m.hypot(v,w3)),miss_m=GEO.inv(*site,xe,ye)[2])

def with_hold(hold,site,rate):
    def g(x):
        param=np.insert(x,2,hold)
        return np.delete(model(param,site,rate)[0],2)
    fit=root(g,[92.9,-34.87,22.,75.,188.],tol=1e-11)
    assert max(abs(g(fit.x)))<.0001
    return model(np.insert(fit.x,2,hold),site,rate)[1]
def optimum(site,rate):
    m=minimize_scalar(lambda h:-with_hold(h,site,rate)['z'],bounds=(15,45),method='bounded',options={'xatol':1e-6})
    return with_hold(m.x,site,rate)
if __name__=='__main__':
    rows=[]
    for name,rate in [('A',3.),('A',3.1),('B',3.)]:
        site=SITES[name]
        row=optimum(site,rate)
        if row['z']>=-1:
            hold=brentq(lambda h:with_hold(h,site,rate)['z']+1,14.,row['hold_s'],xtol=1e-6)
            row=with_hold(hold,site,rate)
        assert row['miss_m']<.01 and abs(row['z']+1)<.02
        rows.append(dict(site=name,rate=rate,**row))
        print(name,rate,np.round(list(row.values()),4))
    save('modified',rows)
