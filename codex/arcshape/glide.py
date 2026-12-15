"""Unpowered local-level trajectory samples with WGS84 position integration. SI internally."""
import math as m
from functools import lru_cache
from dataclasses import dataclass,replace
from pathlib import Path
import csv
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from pyproj import Geod, Transformer
G=9.80665
K=1852./3600
D=m.pi/180
DELTA=8.027
FPM=.3048/60
GEO=Geod(ellps='WGS84')
XYZ=Transformer.from_crs(4979,4978,always_xy=True)
PERTH=np.array([-2368800.,4881100.,-3342000.])
SAT=np.array([18178400.,38050800.,390500.])
SV=np.array([1.5,-1.58,-83.21])
SITES={'A':(92.69278,-34.81045),'B':(92.70389,-34.81773),'C':(92.62271,-34.78569),
       'W':(91.24056,-35.69682),'SE':(92.435,-35.87045)}

@dataclass(frozen=True)
class Model:
    tas:float=360
    h:float=10000
    mass:float=174369
    area:float=427.8
    cd0:float=.034
    k:float=.051
    glide:float=5.6
    roll:float=12
    recovery:float=25
    transition:float=1
    turn:float=30
    drift1:float=0.
    drift2:float=0.
    north:float=0.
    east:float=0.
    level:float=260.
    slope:float=.01753
    heading:float=180.
    shift:float=0.
    begin:float=70.
    finish:float=450.
    def sinks(self):
        return (self.level+self.drift1-182)*FPM/self.slope,(self.level+self.drift2+2)*FPM/self.slope

def atmos(h):
    temp=288.15-.0065*min(h,11000)
    p=101325*(temp/288.15)**(G/.0065/287.05287)*m.exp(-G*max(h-11000,0)/(287.05287*temp))
    return p,p/(287.05287*temp),m.sqrt(1.4*287.05287*temp)

def aero(q,h,v,gamma,dgamma,phi):
    p,rho,a=atmos(h)
    n=(m.cos(gamma)-v/G*dgamma)/m.cos(phi)
    dyn=rho*v*v*q.area/(2*q.mass*G)
    cl=n/dyn
    drag=dyn*(q.cd0+q.k*cl*cl)
    return n,cl,drag

def ramp(q,t):
    if q.finish<=q.begin or q.begin<DELTA+q.transition+q.recovery:raise ValueError('overlap')
    z=min(1.,max(0.,(t-q.begin)/(q.finish-q.begin)))
    return q.shift*D*(3-2*z)*z*z,q.shift*D*6*z*(1-z)/(q.finish-q.begin)
def epochs(q,final):
    initial=m.asin(q.sinks()[0]/(q.tas*K))
    slope=(final-initial)/DELTA
    late=final+slope*.5*q.transition
    # Quadratic transition from the assumed angular trend to zero flight path angle rate
    def angle(t):
        if t<=DELTA: return initial+t*slope,slope
        if t<DELTA+q.transition:
            x=(t-DELTA)/q.transition
            return final+slope*q.transition*x*(1-x*.5),slope*(1-x)
        x=min(1.,(t-DELTA-q.transition)/q.recovery)
        diff=q.glide*D-late
        a,b=ramp(q,t)
        return late+diff*x*x*(3-2*x)+a,diff*6*x*(1-x)/q.recovery+b
    return angle

@lru_cache(maxsize=512)
def calibrate(q):
    # Integrate the two-burst segment for each tentative second flight path angle.
    def residual(final):
        angle=epochs(q,final)
        def ode(t,y):
            h,v=y
            g,dg=angle(t)
            _,_,drag=aero(q,h,v,g,dg,0)
            return [-v*m.sin(g),G*(m.sin(g)-drag)]
        last=solve_ivp(ode,[0,DELTA],[q.h,q.tas*K],method='DOP853',rtol=1e-11,atol=1e-10).y[1,-1]
        return last*m.sin(final)-q.sinks()[1]
    return brentq(residual,0,.95,xtol=1e-12)

def bank(q,t,hold):
    # Raised cosine roll into bank, hold, raised cosine roll out.
    s=t-DELTA-q.transition-q.recovery
    u=max(0.,min(1.,s/q.roll,(hold+2*q.roll-s)/q.roll))
    return q.turn*D*(1-m.cos(m.pi*u))/2

def simulate(q,hold,step=4):
    angle=epochs(q,calibrate(q))
    def ode(t,y):
        h,v,chi,east,north,energy=y
        g,dg=angle(t)
        phi=bank(q,t,hold)
        n,cl,drag=aero(q,h,v,g,dg,phi)
        return [-v*m.sin(g),G*(m.sin(g)-drag),G*n*m.sin(phi)/(v*m.cos(g)),
                v*m.cos(g)*m.sin(chi)+q.east,v*m.cos(g)*m.cos(chi)+q.north,G*drag*v]
    def sea(t,y):return y[0]
    sea.terminal=True
    r=solve_ivp(ode,(0,1000),[q.h,q.tas*K,q.heading*D,0,0,0],
        events=sea,rtol=2e-8,atol=1e-7,method='DOP853',dense_output=True,max_step=step)
    if not r.t_events[0].size: raise ValueError('trajectory did not reach sea level')
    return r

def bto(lon,lat,h,t):
    s=SAT+SV*(t-30.584)
    return (m.dist(s,PERTH)+m.dist(s,XYZ.transform(lon,lat,h)))*2e6/299792458.-495679

def trace(q,hold,r,sampling=.5):
    angle=epochs(q,calibrate(q))
    data=[]
    for t in np.unique(np.r_[np.arange(0,r.t[-1],sampling),DELTA,r.t[-1]]):
        h,v,chi,east,north,energy=r.sol(t)
        g,dg=angle(t)
        phi=bank(q,t,hold)
        n,cl,drag=aero(q,h,v,g,dg,phi)
        p,rho,a=atmos(h)
        mach=v/a
        qc=p*((1+.2*mach**2)**3.5-1)
        cas=340.294*m.sqrt(5*((1+qc/101325)**(2/7)-1))/K
        sink=v*m.sin(g)/FPM
        load=G*n*m.sin(phi)/v/m.cos(g)/D
        error=energy+.5*v*v+G*h-(.5*(q.tas*K)**2+G*q.h)
        data.append([t,h,v/K,chi/D,east,north,sink,phi/D,load,n,cl,mach,cas,error,g/D,drag])
    return np.array(data)

