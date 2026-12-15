"""Replay every fork by integrating specific total energy with fixed-step RK4.
No shared solver, no calls to code under dynamics or forks. SI units.
"""
import numpy as np, math as m, json, csv,sys
from pathlib import Path
from pyproj import Geod,Transformer
from scipy.optimize import brentq

root=Path(sys.argv[1] if len(sys.argv)>1 else '..')
params=json.loads((root/'dynamics/parameters.json').read_text())
rows=np.genfromtxt(root/'forks/endpoints.csv',names=True,delimiter=',')
target=next(r for r in csv.DictReader((root/'dynamics/witness.csv').open()) if r['site']=='A')
assert len(rows)==88 and params['east']==params['north']==params['drift1']==params['drift2']==0
K=1852/3600
G=9.80665
RAD=m.pi/180
DT=8.027
geo=Geod(ellps='WGS84')
v0=K*params['tas']
h0=params['h']
mass=params['mass']
area=params['area']
initial=np.array([h0,G*h0+v0*v0/2,m.pi,np.radians(float(target['first_lat'])),np.radians(float(target['first_lon']))])
g0=m.asin((260-182)/.01753*.3048/60/v0)
w1=(260+2)/.01753*.3048/60

def angles(t,g1):
    rate=(g1-g0)/DT
    if t<=DT:return g0+t*rate,rate
    if t<=DT+1:
        s=t-DT
        return g1+rate*(s-s*s/2),rate*(1-s)
    s=min(1,(t-DT-1)/25)
    a=g1+rate/2
    b=5.6*RAD
    return a+(b-a)*(3*s*s-2*s**3),(b-a)*6*s*(1-s)/25

def rhs(t,Y,g1,holds,check=False):
    h,E,chi,lat,lon=Y
    V=np.sqrt(2*(E-G*h))
    gam,gd=angles(t,g1)
    s=t-34.027
    f=np.clip((np.minimum(s,24+holds-s))/12,0,1)
    bank=30*RAD*np.sin(np.pi*f/2)**2
    T=288.15-.0065*h
    p=101325*(T/288.15)**(G/(287.05287*.0065))
    Q=.5*V*V*p/(287.05287*T)
    n=(m.cos(gam)-gd*V/G)/np.cos(bank)
    L=n*mass*G
    CL=L/(Q*area)
    drag=Q*area*params['cd0']+L**2*params['k']/(Q*area)
    corr=1-.0066943799901413165*np.sin(lat)**2
    rn=6378137/np.sqrt(corr)
    rm=rn*.9933056200098587/corr
    psiRate=n*G*np.sin(bank)/(V*m.cos(gam))
    if check:
        tas=V/K
        mach=V/np.sqrt(1.4*287.05287*T)
        qc=p*((1+mach**2/5)**3.5-1)
        cas=340.294/K*np.sqrt(5*((1+qc/101325)**(2/7)-1))
        verticalAccel=(G*m.sin(gam)-drag/mass)*m.sin(gam)+V*m.cos(gam)*gd
        return np.stack([tas,mach,cas,n,CL,psiRate/RAD,verticalAccel/G,drag/(mass*G)])
    return np.stack([-V*m.sin(gam),-V*drag/mass,psiRate,V*m.cos(gam)*np.cos(chi)/(rm+h),V*m.cos(gam)*np.sin(chi)/(rn+h)/np.cos(lat)])

def rk4(y,t,dt,g1,hs):
    a=rhs(t,y,g1,hs)
    b=rhs(t+dt/2,y+a*dt/2,g1,hs)
    c=rhs(t+dt/2,y+b*dt/2,g1,hs)
    d=rhs(t+dt,y+c*dt,g1,hs)
    return y+dt*(a+2*b+2*c+d)/6

def departure(g1):
    y=initial[:,None]
    for j in range(30):y=rk4(y,DT*j/30,DT/30,g1,np.array([0.]))
    return np.sqrt(2*(y[1,0]-G*y[0,0]))*m.sin(g1)-w1

def run(dt=.1):
    g1=brentq(departure,.2,.6)
    hs=rows['hold_s']
    y=np.repeat(initial[:,None],len(hs),axis=1)
    left=np.ones(len(hs),dtype=bool)
    previous_load=None
    hi=np.full(8,-np.inf)
    lo=-hi
    end=np.zeros_like(y)
    times=np.zeros_like(hs)
    jerk=0.
    for a,b in [(0,DT),(DT,DT+1),(DT+1,34.027),(34.027,46.027),(46.027,96.584),(96.584,530)]:
        N=m.ceil((b-a)/dt)
        step=(b-a)/N
        for j in range(N):
            t=a+j*step
            metrics=rhs(t,y,g1,hs,True)
            hi=np.maximum(hi,np.max(metrics[:,left],axis=1))
            lo=np.minimum(lo,np.min(metrics[:,left],axis=1))
            if previous_load is not None:
                jerk=max(jerk,np.max(abs(metrics[3,left]-previous_load[left])/(t-last_t)))
            previous_load=metrics[3].copy()
            last_t=t
            z=rk4(y,t,step,g1,hs)
            crossed=left & (z[0]<=0)
            if crossed.any():
                ratio=y[0,crossed]/(y[0,crossed]-z[0,crossed])
                end[:,crossed]=y[:,crossed]+ratio*(z[:,crossed]-y[:,crossed])
                times[crossed]=t+step*ratio
                left[crossed]=False
            y=z
            if not left.any():break
        if b==96.584:
            h,_,chi,lat,lon=y
            x,y1,z=Transformer.from_crs(4979,4978,always_xy=True).transform(lon/RAD,lat/RAD,h)
            s=np.array([18178400.,38050800.,390500.])+np.array([1.5,-1.58,-83.21])*(b-30.584)
            diff=s[:,None]-np.array([x,y1,z])
            u=diff/np.linalg.norm(diff,axis=0)
            up=np.array([np.cos(lat)*np.cos(lon),np.cos(lat)*np.sin(lon),np.sin(lat)])
            east=np.array([-np.sin(lon),np.cos(lon),np.zeros_like(lat)])
            north=np.cross(up.T,east.T).T
            along=north*np.cos(chi)+east*np.sin(chi)
            right=east*np.cos(chi)-north*np.sin(chi)
            gam=angles(b,g1)[0]
            ff=np.clip((hs+24-(b-34.027))/12,0,1)
            phi=30*RAD*np.sin(ff*np.pi/2)**2
            normal=np.cos(phi)*(up*np.cos(gam)+along*np.sin(gam))+right*np.sin(phi)
            elevation=np.arcsin((u*up).sum(axis=0))/RAD
            liftangle=np.arcsin((u*normal).sum(axis=0))/RAD
            print('00:21:06, min max h, elevation, normal-based elevation proxy')
            for field in (h,elevation,liftangle):
                print(field.min(),field.max(),'A',field[rows['delta_s']==0][0])
        if b<=46.027:
            assert np.max(np.ptp(y,axis=1))<1e-10
            print('common state at',b,'s, h m, TAS kt, chi lat lon deg',round(y[0,0],4),round(np.sqrt(2*(y[1,0]-G*y[0,0]))/K,4),np.round(y[2:,0]/RAD,7))
    assert not left.any()
    hdg,lat,lon=end[2:]/RAD
    print("drag work J/kg min max", (initial[1]-end[1]).min(), (initial[1]-end[1]).max())
    print("final TAS kt min max",np.sqrt(2*end[1].min())/K,np.sqrt(2*end[1].max())/K)
    error=geo.inv(lon,lat,rows['lon'],rows['lat'])[2]
    print('min/max TAS Mach KCAS load CL yawRate(deg/s) downAccel(g) drag/W')
    print(lo,hi, 'peak load rate',jerk)
    print('peak discrepancy m, seconds, heading deg',error.max(),max(abs(times-rows['duration_s'])),max(abs(hdg-rows['final_heading_deg'])))
    assert error.max()<1.
    print('extremes km',geo.inv(lon[0],lat[0],lon[-1],lat[-1])[2]/1000)
    idx=np.where(rows['delta_s']==0)[0][0]
    for bias in (-5,-1,0,1,5):
        j=np.where(rows['delta_s']==bias)[0][0]
        print(bias,'km vs nominal, delta heading, duration s',geo.inv(lon[idx],lat[idx],lon[j],lat[j])[2]/1000,hdg[j]-hdg[idx],times[j]-times[idx])
    increments=np.where((hs%1)==0)
    x,y=lon[increments],lat[increments]
    dk=geo.inv(x[:-1],y[:-1],x[1:],y[1:])[2]/1000
    print('one second km, min median max',dk.min(),np.median(dk),dk.max())
    print('rearward net NM at 80s',geo.inv(lon[-1],lat[-1],lon[-1],initial[3]/RAD)[2]/1852)
    np.savetxt('replay.csv',np.column_stack([hs,lon,lat,times,hdg,error]),delimiter=',',header='hold,lon,lat,duration,heading,error_m',comments='')
if __name__=='__main__':run()
