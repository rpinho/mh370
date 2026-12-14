"""Alternative integration through Arc 7 with winds at the changed altitude."""
import json
import numpy as np
import physics as ph
from prearc import SOURCE, t, timing, rates, sink, displacement
from concurrent.futures import ProcessPoolExecutor

def run(seed):
    data=dict(np.load(SOURCE))
    rng=np.random.default_rng(seed)
    prob=data['weight']*(data['seed']==seed)
    i=rng.choice(len(prob),4096,p=prob/prob.sum())
    lat,lon=data['arc7_lat'][i],data['arc7_lon'][i]
    p=data['params'][i]
    alt=30.48*p[:,4]
    theta=np.radians(p[:,2])
    wind=ph.NCEPAtmosphere('ncep_r2_20140307_08.npz')
    u,v,T=wind.query(t,p[:,4],lat,lon)
    tas=p[:,3]*np.sqrt(ph.GAMMA_AIR*ph.R_AIR*T)
    sn,cs=np.sin(theta),np.cos(theta)
    g=np.sqrt(tas**2-(u*cs-v*sn)**2)+u*sn+v*cs
    z=sink(lat,lon,alt,g,theta,0)
    ref=timing(lat,lon,alt)
    def integrate(start,stop,la,lo,n,mode,rate=0,dv=0,turn=0):
        def f(s,x,y):
            frac=1+s/120
            angle=theta+np.radians(turn)*frac
            sn,cs=np.sin(angle),np.cos(angle)
            h=alt-60*rate*frac**2
            if mode=='ground':
                gs=g+dv*frac
            else:
                a,b,temp=wind.query(t+s/3600,h/30.48,x,y)
                speed=tas if mode=='tas' else p[:,3]*np.sqrt(ph.GAMMA_AIR*ph.R_AIR*temp)
                gs=np.sqrt(speed**2-(a*cs-b*sn)**2-(rate*frac)**2)+a*sn+b*cs
            rn,re=rates(x,h)
            return rn*gs*cs,re*gs*sn
        dt=(stop-start)/n
        for k in range(n):
            s=start+dt*k
            ax,ay=f(s,la,lo)
            bx,by=f(s+dt/2,la+dt/2*ax,lo+dt/2*ay)
            la,lo=la+dt*bx,lo+dt*by
        return la,lo
    # Matched forward and reverse nominal paths eliminate baseline integration drift.
    def variant(mode,n,rate,dv=0,turn=0):
        x,y=integrate(0,-120,lat,lon,n,mode)
        a,b=integrate(-120,0,x,y,n,mode,rate,dv,turn)
        return timing(a,b,alt-60*rate)-ref
    out={'seed':seed,'n':len(i)}
    for mode in ('mach','tas'):
        d=variant(mode,32,z)
        d2=variant(mode,16,z)
        out[mode]=dict(mean_us=float(d.mean()),q05_q95_us=np.quantile(d,[.05,.95]).tolist(),
                       p99_step_diff_us=float(np.quantile(abs(d-d2),.99)))
    out['pressure_clipped_fraction']=float((wind.fl_to_hpa((alt-60*z)/30.48)>wind.p[-1]).mean())
    de,dn=displacement(g,theta,120,20,-10)
    rn,re=rates(lat,alt)
    local=timing(lat+rn*dn,lon+re*de,alt-60*z)-ref
    numeric=variant('ground',32,z,20,-10)
    out['local_plane_p99_error_us']=float(np.quantile(abs(local-numeric),.99))
    out['nominal_p99_error_us']=float(np.quantile(abs(variant('mach',32,0)),.99))
    assert out['nominal_p99_error_us']<.005 and out['local_plane_p99_error_us']<.2
    return out

if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=3) as pool:
        tests=list(pool.map(run,[241381,711023,394733]))
    print(json.dumps(tests,indent=2))
    with open('trajectory.json','w') as f: json.dump(tests,f,indent=2)
