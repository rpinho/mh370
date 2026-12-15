"""Counterfactual paths under the dynamics model, no claim of aircraft control."""
from prior import *
from solve import residual,frequency
def fit(site):
    default=Model(tas=233,h=1900,heading=280,turn=26,roll=10,recovery=16)
    hold=5.
    def run(glide,head):
        q=replace(default,heading=head,glide=glide)
        return q,simulate(q,hold,.7)
    g=brentq(lambda g:run(g,280)[1].t[-1]-DELTA-88,3,4.,xtol=1e-7)
    def score(head):
        q,r=run(g,head)
        return residual(q,SITES[site],r)[-1]+1
    head=brentq(score,245.,297.,xtol=1e-6)
    q,r=run(g,head)
    a,b,times,z=residual(q,SITES[site],r,.1)
    freq=frequency(q,r,a,b)
    d=trace(q,hold,r,.1)
    # Keep the preceding turn bank, timing of the end of the roll-out and descent onset fixed.
    def earlier(sec):
        return preturn(q,*a,deg=3.2,beta=30.,seconds=sec,end=-5.,off=120.,roll=10.,step=.7)
    sec=brentq(lambda sec:earlier(sec)[0][5]-18040,12.,50.,xtol=1e-7)
    p,prior,angle,phi=earlier(sec)
    x,y,h,tas,psi,t0,f0,c0=p
    paths=[]
    for t in np.r_[np.arange(-PREV,-120.,1.),np.arange(-120,0,.1)]:
        if t < -120:
            h0,v,chi,e,n=prior.y[:,-1]
            e+=(t+120)*v*m.sin(chi)
            n+=(t+120)*v*m.cos(chi)
        else:h0,v,chi,e,n=prior.sol(t)
        gamma,dgamma=angle(t)
        roll=phi(t)
        lift,cl,drag=aero(q,h0,v,gamma,dgamma,roll)
        theta=G*lift*m.sin(roll)/v/m.cos(gamma)/D
        paths.append([t,h0,v/K,chi/D,e,n,v*m.sin(gamma)/FPM,roll/D,theta,lift,cl,
          v/atmos(h0)[2],cas(h0,v),np.nan,gamma/D,drag])
    pth=np.vstack([paths,d])
    lon,lat=walk(*SITES[site],pth[::-1,4],pth[::-1,5],pth[::-1,1],True)
    np.savetxt(Path(__file__).parent/f'path_{site}.csv',np.column_stack([pth,lon[::-1],lat[::-1]]),
        delimiter=',',fmt='%.9f',comments='',header='t_s,h_m,tas_kt,heading_deg,e_m,n_m,sink_fpm,bank_deg,turn_dps,lift_g,CL,Mach,KCAS,energy_err_postfirst_J_kg,gamma_deg,drag_W,lon,lat')
    # Independent geometry check using fully interpolated satellite motion
    signal=[]
    for epoch in [-PREV,0.,DELTA]:
        i=np.argmin(abs(pth[:,0]-epoch))
        t,h0,v,psi0,e,n,sink=pth[i,:7]
        horizontal=m.sqrt((v*K)**2-(sink*FPM)**2)
        signal.append(obs(t,lon[::-1][i],lat[::-1][i],h0,
          horizontal*m.sin(psi0*D),horizontal*m.cos(psi0*D),sink*FPM))
    y1,y2=signal[1:]
    w=1/np.square([63.,43.])
    zcheck=w@np.array([y1[0]-18400,y2[0]-18380])/m.sqrt(w.sum())
    assert abs(zcheck+1)<.003
    assert abs(signal[0][0]-18040)<.1 and abs(signal[0][1]-252)<7
    assert abs(y1[1]-182)<13 and abs(y2[1]+2)<13
    assert abs(r.t[-1]-DELTA-88)<.002
    assert 0.1<pth[:,9].min() and pth[:,9].max()<2 and pth[:,10].max()<1.2
    assert pth[:,11].max()<.85 and pth[:,12].max()<330
    # Exact raised-cosine maximum roll rate is bank times pi / (2 times roll duration).
    return dict(site=site,heading_deg=head,glide_deg=g,pre_turn_hold_s=sec,pre_lat=y,pre_lon=x,
      pre_h_m=h,pre_tas_kt=tas,pre_heading_deg=psi,pre_BTO_us=t0,pre_BFO_Hz=f0,first_lat=a[1],first_lon=a[0],
      second_lat=b[1],second_lon=b[0],second_h_m=r.sol(DELTA)[0],
      first_BTO_us=y1[0],second_BTO_us=y2[0],z=zcheck,first_BFO_Hz=y1[1],second_BFO_Hz=y2[1],
      time_after_second_s=r.t[-1]-DELTA,end_heading_deg=d[-1,3],peak_KCAS=pth[:,12].max(),peak_M=pth[:,11].max(),
      min_lift=pth[:,9].min(),max_lift=pth[:,9].max(),peak_CL=pth[:,10].max(),peak_turn_dps=pth[:,8].max(),
      peak_roll_dps=30*m.pi/20,max_energy_err_J_kg=abs(d[:,13]).max(),peak_sink_fpm=d[:,6].max())
if __name__=='__main__':
    rows=[]
    for s in ['A','B']:
        row=fit(s);rows.append(row)
        print(row)
    save('examples',rows)
