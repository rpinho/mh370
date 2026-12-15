import math
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from pyproj import Geod,Transformer
from pathlib import Path
import json,csv
G=9.80665
d=np.pi/180.
g=Geod(ellps='WGS84')
X=Transformer.from_crs(4979,4978,always_xy=True)
S=427.8
M=174369
R=287.05287
V=185.2
FPM=.3048/60.
T=8.027
C=T+1
WT=M*G
sink=np.array([78.,262.])*FPM/.01753
ga0=math.asin(sink[0]/V)
origin=np.array([92.71763135769416,-35.09500712580774])
goal=np.array([92.435,-35.87045])
initial=np.r_[10000.,V,np.pi,origin*d,0.]
def air(h):
    temp=288.15-.0065*min(h,11000.)
    P=101325.*(temp/288.15)**(G/R/.0065)*math.exp(-G/(R*temp)*max(0.,h-11000.))
    return P,P/(temp*R),math.sqrt(1.4*temp*R)
def evalstate(y,a,da,bank):
    h,v,psi,lon,lat,E=y
    si,co=math.sin(a),math.cos(a)
    pressure,rho,sound=air(h)
    lift=(co-v*da/G)/math.cos(bank)
    q=.5*rho*S*v*v/WT
    cl=lift/q
    D=.034*q+.051*lift*cl
    r=1-g.es*math.sin(lat)**2
    rn=g.a/math.sqrt(r)
    vhor=v*co
    dy=np.array([-v*si,G*(si-D),G*lift*math.sin(bank)/vhor,vhor*math.sin(psi)/(math.cos(lat)*(rn+h)),vhor*math.cos(psi)/(rn*(1-g.es)/r+h),G*v*D])
    mach=v/sound
    qc=pressure*math.expm1(3.5*math.log1p(.2*mach*mach))
    cas=340.294*math.sqrt(5*math.expm1(2./7*math.log1p(qc/101325.)))*3600/1852.
    return dy,(lift,cl,mach,cas)
def original(f):
    u=(f-ga0)/T
    def pre(t):
        if t<=T:return ga0+t*u,u,0.
        k=t-T
        return f+u*(k-k*k/2),u*(1-k),0.
    return pre
def integrate(y,t0,t1,profile,step=.5):
    def ode(t,y):return evalstate(y,*profile(t))[0]
    def ground(t,y):return y[0]
    ground.terminal=True
    r=solve_ivp(ode,[t0,t1],y,method='DOP853',atol=1e-11,rtol=1e-11,max_step=step,dense_output=True,events=ground)
    assert r.success
    return r
def fixed():
    def err(f):
        r=integrate(initial,0,T,original(f))
        return r.y[1,-1]*math.sin(f)-sink[1]
    f=brentq(err,.2,.7,xtol=1e-14)
    p=original(f)
    r=integrate(initial,0,C,p,.05)
    return f,p,r
def loc(y):
    return np.asarray(y[3:5])/d
def distance(x,y):
    return g.inv(*x,*y)[2]
def energy(y):
    return G*y[0]+.5*y[1]**2+y[5]
def write(name,rows):
    with open(name,'w') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader();writer.writerows(rows)
