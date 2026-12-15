import numpy as np
import pyproj
from clock import receiver
from controls import check
g=pyproj.Geod(ellps='WGS84')
station=receiver()['H01W']
def direct(lon,lat,bearing,s):
    # Direct Vincenty formula independently of PROJ inverse.
    f=1/298.257223563
    a=6378137.;b=a*(1-f)
    A1=np.radians(bearing);U1=np.arctan((1-f)*np.tan(np.radians(lat)))
    sin,cos=np.sin,np.cos
    sig1=np.arctan2(np.tan(U1),cos(A1));sa=cos(U1)*sin(A1)
    cc=1-sa**2;u=cc*(a*a-b*b)/(b*b)
    A=1+u/16384*(4096+u*(-768+u*(320-175*u)))
    B=u/1024*(256+u*(-128+u*(74-47*u)))
    sigma=s/(b*A)
    for i in range(8):
        M=cos(2*sig1+sigma)
        sigma=s/(b*A)+B*sin(sigma)*(M+B/4*(cos(sigma)*(2*M*M-1)-B/6*M*(4*sin(sigma)**2-3)*(4*M*M-3)))
    tmp=sin(U1)*sin(sigma)-cos(U1)*cos(sigma)*cos(A1)
    lat2=np.arctan2(sin(U1)*cos(sigma)+cos(U1)*sin(sigma)*cos(A1),(1-f)*np.hypot(sa,tmp))
    lam=np.arctan2(sin(sigma)*sin(A1),cos(U1)*cos(sigma)-sin(U1)*sin(sigma)*cos(A1))
    C=f/16*cc*(4+f*(4-3*cc))
    L=lam-(1-C)*f*sa*(sigma+C*sin(sigma)*(M+C*cos(sigma)*(2*M*M-1)))
    return lon+np.degrees(L),np.degrees(lat2)
def compare(X,Y):
    az,_,d=g.inv(np.full_like(X,station[0]),np.full_like(X,station[1]),X,Y)
    return az%360,d
def test():
    rng=np.random.default_rng(6526)
    n=4096;phi=rng.uniform(220,300,n);s=rng.uniform(1400.,2500.,n)*1000
    v=rng.uniform(1470,1510,n);T=rng.uniform(350,550,n)
    z=T+s/v
    x,y=direct(*station,phi,s)
    az,d=compare(x,y)
    dt=abs((T+d/v)-z); da=abs(az-phi)
    assert np.all(dt<.001) and np.all(da<.001)
    print('recovered',n,'max errors',max(dt),max(da))
    for tag,idx,off in [('permuted',rng.permutation(n),0.),('far',np.arange(n),20.),('close',np.arange(n),1.)]:
        within=abs(T+off+d[idx]/v-z)<=2
        both=within&(abs(az[idx]-phi)<.25)
        print(tag,within.sum(),both.sum())
        if tag=='permuted':assert both.sum()<n/100
        elif tag=='far':assert not within.any()
        else:assert both.all()
if __name__=='__main__':test();check()
