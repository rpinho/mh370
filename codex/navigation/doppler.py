"""Evaluate the first five nonterminal offsets out of sample; no vertical velocity."""
from navigation import *
def unit(v):
    return v/np.linalg.norm(v,axis=-1)[...,None]
def doppler(lon,lat,az,kph,comph=0):
    # Equation 2 with measured EAFC + satellite oscillator terms from Table 9.
    rx=ecef(lon,lat,np.full(5,10000))
    lonr,latr,azr=np.deg2rad([lon,lat,az])
    east=np.array([-np.sin(lonr),np.cos(lonr),np.zeros(5)]).T
    north=np.array([-np.cos(lonr)*np.sin(latr),-np.sin(lonr)*np.sin(latr),np.cos(latr)]).T
    v=(east*np.sin(azr[:,None])+north*np.cos(azr[:,None]))*(kph[:,None]/3600)
    def dot(a,b):return np.sum(a*b,axis=1)
    # nominal satellite on equator, ECEF km
    ideal=42164*np.array([np.cos(np.deg2rad(64.5)),np.sin(np.deg2rad(64.5)),0])
    real=sat[:5]
    sv=s0[:5,3:]
    u=unit(real-rx)
    up=1646.6525/c*dot(u,v-sv)
    comp=-1646.6525/c*dot(unit(ideal-ecef(lon,lat,np.full(5,comph))),v)
    down=-3615.1525/c*dot(unit(real-perth),sv)
    pred=150 + up+comp+down+np.array([-1,-1,-18,-29,-38])
    return pred
def test():
    target=np.array([108,143,170,203,252])
    for h in [0,10000]:
        pred=doppler(np.array([93.7,92.9,92.7,92.9,93]),np.array([0.,-7.5,-15,-22.5,-33.7]),
                     np.array([186,182,180,179,180]),np.array([800,829,829,829,829]),h)
        print('Table 9 replay',h,np.round(pred,2),'error',np.round(pred-target,2))
def dynamic(row,comph):
    mode=row['model']; lat=-float(row['latS']);lon=float(row['lonE'])
    dt=t[-1]-t[:5]
    speed=float(row['speed_knots']);delta=float(row['early_speed_delta'])
    az=float(row['reverse_azimuth'])
    d=(dt*(speed+delta*dt/(2*dt[0]))-(.15*509*speed if mode=='slow' else 0))*1852/3600
    x,y,head=geod.fwd(np.full(5,lon),np.full(5,lat),np.full(5,az),d)
    residual=doppler(x,y,head,(speed+delta*dt/dt[0])*1.852,comph)-[111,141,168,204,252]
    return [mode,comph,-lat,float(row['rms_km']),np.sqrt(np.mean(residual**2)),max(abs(residual)),np.ptp(residual)/2,*residual]
if __name__=='__main__':
    test(); data=[]
    for h in [0,10000]:
        for mode in ['constant','slow','speed']:
            with open('fit.csv') as f: rows=[dynamic(row,h) for row in csv.DictReader(f) if row['model']==mode]
            data+=rows
            best=min(rows,key=lambda v:v[4])
            ok=[r[2] for r in rows if r[5]<=7]
            print(h,mode,'best at',np.round(best[2:],2),'all <=7Hz',(min(ok),max(ok)) if ok else 'none')
    save('doppler','mode comp_m latS bto_rms_km bfo_rms_hz max_hz best_const_shift_max_hz t1941 t2041 t2141 t2241 t0011',data)
