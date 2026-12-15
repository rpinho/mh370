"""Independent replay of exported witness tables. No import of the ODE or fitting modules."""
import csv
import numpy as np
from pyproj import Geod,Transformer
from scipy.interpolate import CubicHermiteSpline
from scipy.integrate import cumulative_trapezoid
earth=Geod(ellps='WGS84')
tr=Transformer.from_crs(4979,4978,always_xy=True)
sat=CubicHermiteSpline([-600.,0.],[[18177500.,38051700.,440000.],[18178400.,38050800.,390500.]],
                       [[1.6,-1.51,-81.88],[1.5,-1.58,-83.21]])
perth=np.array([-2368800.,4881100.,-3342000.])
nom=42164000*np.array([np.cos(np.radians(64.5)),np.sin(np.radians(64.5)),0.])
def check(name):
    p=np.loadtxt('path_'+name+'.csv',delimiter=',',skiprows=1).T
    t,x,y,h,k,course,sink,roll,rate,n,cl,mach,cas,ga,drag=p
    assert np.all(np.diff(t)>0)
    v=k*1852/3600
    g=np.radians(ga)
    phi=np.radians(roll)
    gee=9.80665
    assert max(abs(sink*.3048/60-v*np.sin(g)))<1e-6
    # Separately recompute predicted kinetic+potential change from drag work.
    temp=288.15-.0065*np.minimum(h,11000)
    pressure=101325*(temp/288.15)**(gee/(287.05287*.0065))*np.exp(-gee*np.maximum(0,h-11000)/(287.05287*temp))
    dyn=.5*pressure/(287.05287*temp)*v**2*427.8/(174369*gee)
    assert max(abs(cl*dyn-n))<1e-6
    force=dyn*(.034+.051*cl**2)
    assert max(abs(force-drag))<1e-6
    start=t>=-120
    energy=(.5*v*v+gee*h)[start]
    residual=energy-energy[0]+cumulative_trapezoid((gee*force*v)[start],t[start],initial=0)
    assert max(abs(residual))<1
    # Integrate independently along heading and flight path axes.
    heading=gee*n*np.sin(phi)/(v*np.cos(g))
    path=gee*(np.cos(g)-n*np.cos(phi))/v
    angular=np.max(np.abs(np.r_[g-g[0]-cumulative_trapezoid(path,t,initial=0),
            np.radians(course-course[0])-cumulative_trapezoid(heading,t,initial=0)]))
    zerr=max(abs(h-h[0]+cumulative_trapezoid(v*np.sin(g),t,initial=0)))
    assert angular<.0002 and zerr<.3
    # Surface position from independent sequential WGS84 direct geodesics.
    X,Y=x[0],y[0]
    f=1/298.257223563
    e2=f*(2-f)
    rn=6378137/np.sqrt(1-e2*np.sin(np.radians(y))**2)
    rm=rn*(1-e2)/(1-e2*np.sin(np.radians(y))**2)
    u=v*np.cos(g)*np.sin(np.radians(course))*rn/(rn+h)
    w=v*np.cos(g)*np.cos(np.radians(course))*rm/(rm+h)
    dt=np.diff(t)
    de=.5*(u[1:]+u[:-1])*dt
    dn=.5*(w[1:]+w[:-1])*dt
    for az,d in zip(np.degrees(np.arctan2(de,dn)),np.hypot(de,dn)):
        X,Y,_=earth.fwd(X,Y,az,d)
    miss=earth.inv(x[-1],y[-1],X,Y)[2]
    assert miss<2
    # Ground receive times and finite path derivatives, all three epochs.
    offsets=[]
    freqs=[]
    for epoch in [-509.488,0,8.027]:
        j=np.argmin(abs(t-epoch))
        assert abs(t[j]-epoch)<1e-8
        r=np.array(tr.transform(x[j],y[j],h[j]))
        r0=np.array(tr.transform(x[j],y[j],0.))
        up=(r-r0)/h[j]
        east=np.array([-np.sin(np.radians(x[j])),np.cos(np.radians(x[j])),0])
        north=np.cross(up,east)
        vh=(north*np.cos(np.radians(course[j]))+east*np.sin(np.radians(course[j])))*v[j]*np.cos(g[j])
        def distances(d):
            s=sat(epoch-30.584+d)
            va=vh-up*sink[j]*.3048/60
            return np.array([np.linalg.norm(s-r-d*va),np.linalg.norm(s-perth),np.linalg.norm(nom-r0-d*vh)])
        off=distances(0)[:2].sum()*2e6/299792458.-495679.
        slopes=(distances(.1)-distances(-.1))/.2
        frequency=112. + np.array([-1646652500.,-3615152500.,1646652500.])@slopes/299792458.
        offsets.append(off)
        freqs.append(frequency)
    err=np.array(offsets)-[18040,18400,18380]
    hz=np.array(freqs)-[252,182,-2]
    assert (abs(err)<[29,63,43]).all() and (abs(hz)<[7,13,13]).all()
    assert min(n)>.1 and max(n)<2 and max(cl)<1.2 and max(mach)<.85 and max(cas)<330
    print(name,'max power-off energy error J/kg, angular error rad, height error m, landing miss m',
        np.round([max(abs(residual)),angular,zerr,miss],6),'BTO us',np.round(err,3),'BFO Hz',np.round(hz,3))
if __name__=='__main__':
    for name in ['A','B','C','W','SE']: check(name)
