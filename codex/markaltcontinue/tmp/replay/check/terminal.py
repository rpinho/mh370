import numpy as np,zipfile,csv,sys
from pathlib import Path
from numpy.linalg import norm
from scipy.optimize import brentq
from scipy.integrate import solve_ivp
G=9.80665
ROOT=Path('../../markradio15/src')
def history(i):
    with zipfile.ZipFile(ROOT/'boeing.zip') as z:
        a=np.loadtxt(z.open('Case %02d.csv'%i),delimiter=',',skiprows=1)
    assert np.array_equal(a[:,0],np.arange(len(a)))
    return a[:,1:]*[1852,1852,.3048]
def state(i):
    p=history(i)
    acc=p[-1]-2*p[-2]+p[-3]
    vel=p[-1]-p[-2]+acc/2
    return p[-1,2],vel,acc
def fields(v,a):
    speed=norm(v)
    heading=np.arctan2(v[0],v[1])
    climb=np.arcsin(v[2]/speed)
    right=np.array([np.cos(heading),-np.sin(heading),0])
    above=np.cross(right,v)/speed
    force=a+np.array([0,0,G])
    drag=-np.dot(force,v)/speed
    lift=np.hypot(np.dot(force,above),np.dot(force,right))
    return speed,heading,climb,drag,lift,np.arctan2(np.dot(force,right),np.dot(force,above))
def hit(h,d,a):
    if h<=0:return 0.
    if d*d<2*h*a or (d<=0 and a>=0):return np.inf
    return 2*h/(d+np.sqrt(max(0,d*d-2*h*a)))
def contact(h,d,current,cap,lag):
    t=hit(h,d,current)
    if t<=lag:return t
    return lag+hit(h-d*lag+current*lag*lag/2,d-current*lag,cap)
def controls():
    rng=np.random.default_rng(51401005)
    for i in range(4096):
        h,d,a=rng.uniform([90,65,-5],[260,200,6])
        lag=rng.uniform(0,.35)
        crit=(d-a*lag)**2/(2*(h-d*lag+a*lag**2/2))
        u=crit*rng.uniform(.1,.99999)
        T=contact(h,d,a,u,lag)
        z=lambda t:h-d*t+a*t*t/2+(u-a)*max(t-lag,0)**2/2
        t=brentq(z,0,lag+(d-a*lag)/u)
        assert abs(T-t)<1.e-8 and z(T+.0001)<0
        v=1.01*crit
        assert np.isinf(contact(h,d,a,v,lag))
    print('4096 finite bracketing checks and 4096 threshold reversals passed')
def write(name,rows):
    with open(name+'.csv','w') as f:
        w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
        w.writeheader()
        for row in rows:w.writerow({k:round(float(v),7) if isinstance(v,(float,np.floating)) else v for k,v in row.items()})
def run():
    table=[];bounds=[]
    for i in range(1,11):
        H,v,a=state(i)
        S,hdg,climb,D,L,bank=fields(v,a)
        table.append(dict(case=i,height=H,speed=S,down=-v[2],heading=np.degrees(hdg),dive=-np.degrees(climb),
                bank=np.degrees(bank),drag=D,lift=L,net_up=a[2],force_g=np.hypot(D,L)/G))
        for floor in (0,10):
            for force in (2.5,5.):
                for lag in (0,.25,.5,1,2,3,4):
                    for box in (False,True):
                        s=S*(1+.02*box);h=H-floor+box*15
                        d=S*(1-.02*box)*np.sin(-climb-box*np.deg2rad(5))
                        if d<0:d=S*(1+.02*box)*np.sin(-climb-box*np.deg2rad(5))
                        T=contact(h,d,a[2],G*(force-1),lag)
                        bounds.append(dict(case=i,floor=floor,force_g=force,lag=lag,box=box,
                            T=T,travel=T*np.sqrt(s*s+2*G*max(h,0))))
    write('states',table);write('bounds',bounds)
if __name__=='__main__':
    controls()
    run()
