"""Two-burst MH370 timing sensitivity. Run in work/timing with numpy, scipy and pyproj."""
import csv
from pathlib import Path
from itertools import product
from functools import lru_cache
from dataclasses import dataclass, replace
import numpy as np
from scipy.optimize import brentq, minimize_scalar
import pyproj

geo = pyproj.Geod(ellps='WGS84')
trans = pyproj.Transformer.from_crs(4979,4978,always_xy=True)
# Ashton et al., epoch 00:20:00. Seconds relative to 00:19:29.
S = np.array([18178.4,38050.8,390.5])
V = np.array([.0015,-.00158,-.08321])
P = np.array([-2368.8,4881.1,-3342.0])
bias, c = -495679., .299792458
r1, r2 = 23000 - 4600, 49660
sites = dict(west=(91.24056,-35.69682),southeast=(92.435,-35.87045),
             north=(92.69278,-34.81045),north2=(92.70389,-34.81773))

@dataclass(frozen=True)
class Case:
    step: float=7820
    s1: float=63
    s2: float=43
    rho: float=0
    h: float=10000
    track: float=180
    kt: float=473
    sink: float=14400
    start: float=.416
    dt: float=8.027
    both: bool=True

def timing(x,y,h,t):
    sat = S+(t-31)*V
    ac = np.asarray(trans.transform(x,y,h))/1000.
    return 2*(np.linalg.norm(sat-P)+np.linalg.norm(sat-ac))/c+bias

def weights(q):
    cov = q.rho*q.s1*q.s2
    var = q.s1**2+q.s2**2-2*cov
    if not q.both:
        return 0.,q.s1,var**.5
    return (q.s1**2-cov)/var, ((q.s1*q.s2)**2*(1-q.rho**2)/var)**.5,var**.5

def advance(x,y,q):
    x2,y2,_ = geo.fwd(x,y,q.track,q.kt*1852*q.dt/3600)
    return x2,y2,q.h-q.sink*.3048*q.dt/60

@lru_cache(maxsize=50000)
def pair(y,q,z=0):
    w,sd,noise = weights(q)
    def residual(x):
        return (1-w)*(timing(x,y,q.h,q.start)-r1) + w*(timing(*advance(x,y,q),q.start+q.dt)-(r2-4*q.step))-sd*z
    x = brentq(residual,65,140,xtol=1e-10)
    xx,yy,hh = advance(x,y,q)
    assert hh>0
    a = timing(x,y,q.h,q.start)
    b = timing(xx,yy,hh,q.start+q.dt)
    return x,xx,yy,hh,a-r1,b-a,((r2-4*q.step)-r1-(b-a))/noise,timing(x,y,q.h,0)-r1

def nearest(site,q,z=0,second=False,angles=False):
    tx,ty = site
    def vec(y):
        x,xx,yy,*_ = pair(y,q,z)
        az,_,d = geo.inv(xx if second else x,yy if second else y,tx,ty)
        return d/1852,abs((az-q.track+180)%360-180)
    m=minimize_scalar(lambda y:vec(y)[0],bounds=(ty-1,ty+1),method='bounded',options={'xatol':1e-8})
    assert m.success
    x,xx,yy,*_ = pair(m.x,q,z)
    sign = 1 if tx>(xx if second else x) else -1
    change=None
    if angles and m.fun<25:
        ends=[brentq(lambda y:vec(y)[0]-25,n,m.x) for n in (ty-1,ty+1)]
        best=minimize_scalar(lambda y:vec(y)[1],bounds=ends,method='bounded')
        change=min([best.fun,vec(ends[0])[1],vec(ends[1])[1]])
    return sign*m.fun,change

def save(name,fields,rows):
    with open(name+'.csv','w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(fields.split())
        writer.writerows(rows)

def main():
    # Kuala Lumpur gate check using ATSB 2014, Table 2, 16:27:59 UTC.
    gate_bto,gate_delay=14920,510581
    printed=-499962-4283
    assert abs(gate_delay+bias-gate_bto)<30
    assert abs(gate_delay+printed-gate_bto)>8000
    assert abs(r2-4*7820-r1)<50 and all(abs(r2-i*7820-r1)>7000 for i in [3,5])
    base=Case()
    scenarios=dict(first=replace(base,both=False),pair=base,
        text62=replace(base,s1=62),clock=replace(base,step=7812.5),
        simple8=replace(base,start=0,dt=8),static=replace(base,kt=0,sink=0),
        negative=replace(base,rho=-.5),positive=replace(base,rho=.5),
        equal=replace(base,s2=63),low=replace(base,h=5000),
        high=replace(base,h=11500),east=replace(base,track=135),southwest=replace(base,track=225),
        reversed=replace(base,track=0))
    rows=[]
    points=[]
    area=[]
    ref=Path('../navigation/sweep.csv')
    if ref.exists():
        prior=np.loadtxt(ref,delimiter=',',skiprows=1)
        prior=prior[prior[:,1]==25]
    for label,q in scenarios.items():
        x,xx,yy,hh,e,d,n,e0=pair(-35,q)
        w,sd,_=weights(q)
        rows.append([label,*q.__dict__.values(),r2-4*q.step,w,sd,x,xx,yy,hh,d,e,n,e0])
        if ref.exists() and q.h==10000:
            area.append([label,e0,*[np.interp(e0,prior[:,0],prior[:,j]) for j in (3,4)]])
        print(label,'delta,fit,sigma,z',np.round([d,e,sd,n],3))
        for name,site in sites.items():
            nominal,angle = nearest(site,q,angles=True)
            lo,hi = [nearest(site,q,z)[0] for z in (1,-1)]
            second,_=nearest(site,q,second=True)
            cap2=500*hh/.3048/14600/60
            sink2=500*hh/.3048/abs(second)/60
            # Approximate threshold in standard deviations, verified by direct root below for key scenarios.
            assert lo<nominal<hi and abs(second-nominal)<=q.kt*q.dt/3600+0.001
            thresholds=[]
            for lim in (15,25):
                if label in ('first','pair','clock','low','high'):
                    thresholds.append(brentq(lambda z:nearest(site,q,z)[0]-np.sign(nominal)*lim,-8,8))
                else:
                    thresholds.append(None)
            points.append([label,name,*site,nominal,lo,hi,angle,second,cap2,sink2,*thresholds])
            if label in ('first','pair','clock','low','high'):
                print(' ',name,np.round([nominal,lo,hi,angle or np.nan,second,cap2,sink2,*thresholds],2))
    grid=[]
    for h,tr,kt,sink,y in product([5000,10000,11500],range(135,226,15),[400,473,500],[9200,14400,19600],[-36,-35,-34]):
        q=replace(base,h=h,track=tr,kt=kt,sink=sink)
        *_,e,d,n,e0=pair(y,q)
        grid.append([h,tr,kt,sink,y,d,e,n,e0])
    print('Motion grid ranges (delta,shift,z,old shift)',np.round(np.array(grid)[:,5:].min(axis=0),3),np.round(np.array(grid)[:,5:].max(axis=0),3))
    if area:
        for a in area: print(a[0],'area',np.round(a[1:],2))
        save('area','case old_epoch_shift_us inner_km2 outer_km2',area)
    save('cases','case step_us s1_us s2_us rho h1_m track_deg speed_kt sink_fpm t1_fraction_s dt_s both corrected_R1200_us w2 sigma_us lon1_at35S lon2 lat2 h2_m delta_us fit_shift_us difference_z old_epoch_shift_us',rows)
    save('probes','case site lon lat signed_min_nm signed_min_at_zplus1_nm signed_min_at_zminus1_nm min_direction_change_25nm_deg signed_min_from_second_nm max_after_second_nm max_mean_sink_after_second_fpm shift_z_to_15nm shift_z_to_25nm',points)
    save('motion','h1_m track_deg speed_kt sink_fpm lat delta_us fit_shift_us difference_z old_epoch_shift_us',grid)
if __name__=='__main__':
    main()
