"""Reconstruct the prescribed backward segment from the first burst and check both later transmissions."""
from dynam import *
from gates import run
def sat(t): # time from common ephemeris reference in seconds
    a=np.array([18177500.,38051700.,440000.])
    b=np.array([18178400.,38050800.,390500.])
    u=np.array([1.60,-1.51,-81.88])
    w=np.array([1.5,-1.58,-83.21])
    x=t/600+1
    pos=a+600*x*u+x*x*(3*(b-a)-600*(w+2*u))+x*x*x*(2*(a-b)+600*(w+u))
    vel=u+x*(6*(b-a)/600-2*w-4*u)+x*x*(6*(a-b)/600+3*(w+u))
    return pos,vel,b+t*w
def burst(t,z,alpha):
    s,v,linear=sat(t-30.584)
    h,speed,psi,lon,lat,e=z
    xyz=np.array(X.transform(*loc(z),h))
    ref=np.array(X.transform(*loc(z),0.))
    norm=np.linalg.norm
    def unit(x):return x/norm(x)
    upright=unit(np.array([math.cos(lon)*math.cos(lat),math.sin(lon)*math.cos(lat),math.sin(lat)]))
    east=np.array([-math.sin(lon),math.cos(lon),0.])
    north=np.cross(upright,east)
    motion=speed*(east*math.sin(psi)+north*math.cos(psi))*math.cos(alpha)
    velocity=motion-speed*math.sin(alpha)*upright
    gs=np.array([-2368800.,4881100.,-3342000.])
    ideal=42164000.*np.array([math.cos(64.5*d),math.sin(64.5*d),0.])
    hz=112+(1646652500*(unit(s-xyz)@(velocity-v)-unit(ideal-ref)@motion)-3615152500*(unit(s-gs)@v))/299792458.
    def bto(p):return 2e6*(norm(p-gs)+norm(p-xyz))/299792458.-495679
    return bto(s),bto(linear),hz
def runback():
    f,p,q=fixed()
    slope=p(0)[1];plateau=3.7*d
    w=2*(ga0-plateau)/slope
    assert 0<w<108
    def prior(t):
        if t>=-w:
            k=1+t/w
            return plateau+.5*slope*w*k*k,slope*k,0.
        s=min(1.,max(0.,(120+t)/12))
        return plateau*(3*s*s-2*s**3),plateau*(s-s*s)*.5,0.
    assert np.max(abs(np.subtract(prior(0),p(0))))<1e-10
    unpowered=integrate(initial,0,-120,prior,.05)
    z=unpowered.y[:,-1]
    def earlier(t,y):
        dy=evalstate(y,0.,0.,0.)[0]
        dy[1]=dy[5]=0.
        return dy
    r=solve_ivp(earlier,[-120,-509.488],z,rtol=1e-11,atol=1e-12,max_step=1.)
    assert r.success
    out=[]
    for t,y,a,bt,bf in [(-509.488,r.y[:,-1],0.,18040,252),(0,initial,ga0,18400,182),(T,q.sol(T),f,18380,-2)]:
        herm,lin,hz=burst(t,y,a)
        out.append(dict(t=t,lon=loc(y)[0],lat=loc(y)[1],h=y[0],kt=y[1]*3600/1852,sink=y[1]*np.sin(a)/FPM,
                        timing_us=(herm if t<0 else lin)-bt,hermite_us=herm-bt,bfo_hz=hz-bf))
    times=np.linspace(-120,0,3001)
    data=unpowered.sol(times)
    metrics=np.array([evalstate(row,*prior(t))[1] for t,row in zip(times,data.T)])
    print(out,'pre load, CL, Mach, KCAS maxima',metrics.max(axis=0),'min load',metrics[:,0].min())
    assert abs(out[0]['h']-11470.11541338)<.001 and abs(out[0]['kt']-422.98103576)<1e-4
    assert max(abs(energy(data)-energy(initial)))<.001
    assert np.all(metrics.max(axis=0)<[2.,1.2,.85,330.]) and metrics[:,0].min()>.1
    assert np.max(abs([r['sink'] for r in out[1:]]-sink/FPM))<.01
    assert np.all(np.abs([r['timing_us'] for r in out])<[29,63,43])
    assert np.all(np.abs([r['bfo_hz'] for r in out])<[7,13,13])
    e=np.array([r['timing_us'] for r in out[1:]])
    a=1/np.square([63.,43.])
    print('z',a@e/np.sqrt(a.sum()),'angle at 8.027',f/d,'distance C',distance(loc(q.y[:,-1]),goal))
    return out
if __name__=='__main__':
    run()
    write('prior.csv',runback())
