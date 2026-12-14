"""Finite changes to the Arc 7 timing constraint. No trajectory after that epoch."""
import csv
import hashlib
import json
from pathlib import Path
import numpy as np
from scipy.special import softmax
import physics as ph

SOURCE=Path('../../markproposal/src/samples.npz')
DIGEST='03889e6ec8648fb7e3fab7e11fa8ef597e4a911b49552dadc615d84c788b8ea1'
o=ph.MH370_OBS[-1]
t=o.t_utc_hr
sat,sv=ph.inmarsat_3f1_state(t)
K=2e6/ph.C_LIGHT
S=o.sigma_bto_us
def timing(lat,lon,alt,dt=0):
    p=ph.geodetic_to_ecef(lat,lon,alt)
    s=sat if dt==0 else ph.inmarsat_3f1_state(t+dt/3600)[0]
    return K*(np.linalg.norm(p-s,axis=-1)+np.linalg.norm(ph.GES_ECEF-s))+ph.BTO_BIAS_US

def rates(lat,alt):
    x=np.radians(lat)
    den=np.sqrt(1-ph.WGS84_E2*np.sin(x)**2)
    N=ph.WGS84_A/den
    M=N*(1-ph.WGS84_E2)/den**2
    return np.rad2deg(1/(M+alt)),np.rad2deg(1/((N+alt)*np.cos(x)))

def displacement(g,track,time,dv,turn):
    # Integrated velocity difference relative to nominal straight ground track.
    # G(t)=g+dv*t/T, theta(t)=track+turn*t/T (clockwise from north).
    # Complex displacement = north + i*east.
    a=np.radians(turn)
    if abs(a)<1e-8:
        d=dv*.5
    else:
        i0=np.expm1(1j*a)/(1j*a)
        i1=(np.exp(1j*a)-i0)/(1j*a)
        d=g*(i0-1)+dv*i1
    z=time*np.exp(1j*track)*d
    return z.imag,z.real

def sink(lat,lon,alt,speed,track,bias):
    args=t,lat,lon,alt,speed*np.sin(track),speed*np.cos(track)
    f=ph.predict_bto_bfo(*args)[1]
    slope=ph.predict_bto_bfo(*args,1.)[1]-f
    return (f+bias-o.bfo_hz)/slope

def controls():
    rng=np.random.default_rng(295891)
    n=4096
    lat=rng.uniform(-40,-29,n)
    lon=rng.uniform(85,102,n)
    alt=rng.uniform(9000,12000,n)
    track=np.radians(rng.uniform(170,202,n))
    g=rng.uniform(190,265,n)
    u,v=g*np.sin(track),g*np.cos(track)
    init=timing(lat,lon,alt)
    z=rng.uniform(5,45,n)
    zero,f=ph.predict_bto_bfo(t,lat,lon,alt,u,v)
    same,f2=ph.predict_bto_bfo(t,lat,lon,alt,u,v,-z)
    np.testing.assert_array_equal(zero,same)
    np.testing.assert_allclose(init,zero,atol=1e-8,rtol=0)
    recovered=sink(lat,lon,alt,g,track,o.bfo_hz-f2)
    np.testing.assert_allclose(z,recovered,atol=1e-8,rtol=0)
    de,dn=displacement(g,track,120,-25,13)
    q,w=np.polynomial.legendre.leggauss(12)
    ref=sum(.5*wi*120*((g-25*x)*np.exp(1j*(track+np.radians(13)*x))
                            -g*np.exp(1j*track)) for x,wi in zip((1+q)/2,w))
    np.testing.assert_allclose(de,ref.imag,atol=1e-8,rtol=0)
    np.testing.assert_allclose(dn,ref.real,atol=1e-8,rtol=0)
    # Signed height loss gives a distinct, monotone range change. Recover by
    # direct geometric inversion, then compare with permuted and independent pairs.
    loss=rng.uniform(0,4000,n)
    target=timing(lat,lon,alt-loss)
    ray=sat-ph.geodetic_to_ecef(lat,lon,alt)
    up=ph.enu_velocity_to_ecef(lat,lon,0.,0.,1.)
    along=(ray*up).sum(1)
    d=(target-init)/K
    sol=np.sqrt(along**2+d*(2*np.linalg.norm(ray,axis=1)+d))-along
    err=np.max(abs(sol-loss))
    assert err<1e-5 and (target>init).all()
    order=rng.permutation(n)
    scrambled=int((np.abs(sol[order]-loss[np.roll(order,1)])<.001).sum())
    random=int((np.abs(sol-rng.uniform(0,4000,n))<.001).sum())
    assert scrambled<6 and random<6
    # Power at realistic single-observation noise, fixed reference position.
    obs0=rng.normal(0,S,n)
    pos=obs0+(target-init)
    detect=float((pos>1.645*S).mean())
    false=float((obs0>1.645*S).mean())
    assert .025<false<.075 and false<detect<.20
    return dict(n=n,max_loss_recovery_error_m=float(err),scrambled_within_mm=scrambled,
                independent_within_mm=random,noise_detection=detect,null_detection=false)

def main():
    checks=controls()
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()==DIGEST
    r=dict(np.load(SOURCE))
    lat,lon,p=r['arc7_lat'],r['arc7_lon'],r['params']
    alt=30.48*p[:,4]
    track=np.radians(p[:,2])
    sn,cs=np.sin(track),np.cos(track)
    wind=ph.NCEPAtmosphere('ncep_r2_20140307_08.npz')
    u,v,T=wind.query(t,p[:,4],lat,lon)
    g=np.sqrt(p[:,3]**2*ph.GAMMA_AIR*ph.R_AIR*T-(u*cs-v*sn)**2)+u*sn+v*cs
    base=timing(lat,lon,alt)
    y=base-o.bto_us
    np.testing.assert_allclose(y,r['std_resid'][:,5]*S,atol=1e-8,rtol=0)
    z=sink(lat,lon,alt,g,track,0.)
    per_n,per_e=rates(lat,alt)
    w=r['weight']
    ll=-r['log_q']-.5*r['chi2_total']
    gates=r['fuel_ok']&r['mekar_ok']
    ref=np.where(gates,ll,-np.inf)
    np.testing.assert_allclose(w,softmax(ref),atol=1e-14,rtol=0)
    seed_masks=[r['seed']==seed for seed in np.unique(r['seed'])]
    stats=[]
    ray=sat-ph.geodetic_to_ecef(lat,lon,alt)
    unit=ray/np.linalg.norm(ray,axis=1,keepdims=True)
    def grad(e,n,u):
        return -K*(unit*ph.enu_velocity_to_ecef(lat,lon,e,n,u)).sum(1)
    ge,gn,gu=grad(1.,0.,0.),grad(0.,1.,0.),grad(0.,0.,1.)
    def score(name,la=lat,lo=lon,h=alt,dt=0,bias=0,sd=S,shared=0,mask=gates,
              chi_cut=False,clr=None):
        # Replace only final timing term unless a shared clock comparison is requested.
        delta=timing(la,lo,h,dt)-base
        b=delta+bias
        dc=((y+b)/sd)**2-(y/S)**2
        if shared:
            vec=shared/np.array([29.]*5+[43.])
            dc-=(r['std_resid'][:,:6]@vec+vec[5]*b/S)**2/(1+vec@vec)
        if chi_cut: mask=mask&(r['chi2_total']+dc<=24.)
        target=np.where(mask,ll-.5*dc,-np.inf)
        weight=softmax(target)
        dlat=la-lat
        linear=gn*dlat/per_n+ge*(lo-lon)/per_e+gu*(h-alt)
        seeds=[float((weight[sel]@la[sel])/weight[sel].sum()) for sel in seed_masks]
        stats.append(dict(case=name,loss_m=float(w@(alt-h)),mean_shift_us=float(w@delta),
                timing_bias_us=bias,base_weight_mean_residual_us=float(w@(y+b)),
                mean_residual_us=float(weight@(y+b)),ess=float(1/(weight@weight)),
                max_weight=float(weight.max()),tv=float(abs(weight-w).sum()/2),
                lat_deg=float(weight@la),lon_deg=float(weight@lo),direct_lat_change=float(w@dlat),
                seed_lat_span=float(np.ptp(seeds)),
                radial_equiv_km=float(w@(delta/np.hypot(ge,gn)))/1000,
                max_linear_error_us='' if dt else float(np.max(abs(delta-linear))),
                weighted_gate_pass=float(weight@(r['chi2_total']+dc<=24.)),
                gate_flip_chi2=float(w@((r['chi2_total']<=24.)!=(r['chi2_total']+dc<=24.))),
                gate_flip_1sigma=float(w@((abs(y)<=S)!=(abs(y+b)<=sd))),
                gate_flip_2sigma=float(w@((abs(y)<=2*S)!=(abs(y+b)<=2*sd))),
                mean_sink_ms='' if clr is None else float(weight@clr)))
    score('baseline')
    for seconds in (0,15,30,60,90,120):
        score(f'ramp_{seconds}',h=alt-z*seconds/2,clr=z)
    for seconds in (30,60,120):
        score(f'plateau_{seconds}',h=alt-z*seconds,clr=z)
    # Correct final inferred sink for perturbed position and velocity.
    def scenario(name,s,dv=0,turn=0,bfo=0,mode='ramp',**kw):
        de,dn=displacement(g,track,s,dv,turn)
        la,lo=lat+per_n*dn,lon+per_e*de
        h=alt
        for _ in range(2):
            sink_rate=sink(la,lo,h,g+dv,track+np.radians(turn),bfo)
            h=alt-sink_rate*s*(.5 if mode=='ramp' else 1.)
        assert h.min()>0 and sink_rate.min()>0
        score(name,la,lo,h,clr=sink_rate,**kw)
    for bfo in (-30,30):
        scenario(f'ramp120_bfo_{bfo}',120,bfo=bfo)
    for dv in (-20,20):
        scenario(f'ramp120_dv_{dv}',120,dv=dv)
    for turn in (-10,10):
        scenario(f'ramp120_turn_{turn}',120,turn=turn)
    for dv in (-20,20):
        for turn in (-10,10):
            scenario(f'ramp120_dv_{dv}_turn_{turn}',120,dv=dv,turn=turn)
    for sign in (-1,1):
        scenario(f'stress_{sign}',120,dv=sign*40,turn=-sign*20,bfo=sign*30,mode='plateau')
    for dt in (-1,1):
        score(f'epoch_{dt}',lat+per_n*g*cs*dt,lon+per_e*g*sn*dt,dt=dt)
    for b in (-20,20):
        score(f'arc7_bias_{b}',bias=b)
    score('clock_sd20_shared',shared=20)
    score('clock_sd20_final_only',sd=np.hypot(S,20))
    score('narrow_sigma29',sd=29)
    score('narrow_sigma29_ramp120',sd=29,h=alt-60*z)
    score('chi2_cut',chi_cut=True)
    score('chi2_cut_ramp120',chi_cut=True,h=alt-60*z)
    score('no_fuel',mask=r['mekar_ok'])
    # Approximate a 120 s fuel interruption by undoing 2 min at final flow.
    mass=ph.MASS_ZERO_FUEL_KG+r['fuel_margin_kg']
    burn=33000-r['fuel_margin_kg']-ph.b777_fuel_flow_kg_per_hr(p[:,3],p[:,4],mass)/30.
    mask=r['mekar_ok']&(burn>=25000)&(burn<=36500)
    score('fuel_stop120',mask=mask)
    score('fuel_stop120_ramp',h=alt-60*z,mask=mask)
    np.testing.assert_allclose(stats[0]['lat_deg'],stats[1]['lat_deg'],atol=1e-12)
    assert max(a['max_linear_error_us'] for a in stats if a['max_linear_error_us']!='')<.1
    checks.update(mean_gs_ms=float(w@g),mean_sink_nominal_ms=float(w@z),
                  altitude_us_per_km_loss=float(-1000*w@gu),
                  track_us_per_km=float(1000*w@(ge*sn+gn*cs)),
                  right_us_per_km=float(1000*w@(ge*cs-gn*sn)),
                  mean_nominal_timing_residual_us=float(w@y),
                  sigma43_ground_equiv_km=float(w@(S/np.hypot(ge,gn)))/1000)
    with open('cases.csv','w') as f:
        writer=csv.DictWriter(f,fieldnames=list(stats[0]))
        writer.writeheader()
        writer.writerows(stats)
    with open('checks.json','w') as f: json.dump(checks,f,indent=2)
    print(json.dumps(checks,indent=2))
    for a in stats:
        print(f"{a['case']:28} ΔBTO {a['mean_shift_us']:6.2f}  lat {a['lat_deg']:9.4f}   ESS {int(a['ess']):6}  TV {a['tv']:.4f}")
if __name__=='__main__':
    main()
