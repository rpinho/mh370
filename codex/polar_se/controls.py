import numpy as np
from duct import channel
from concurrent.futures import ProcessPoolExecutor
def batch(seed):
    g=np.random.default_rng(seed); n=1024
    minimum=g.uniform(1450,1510,n); off=g.uniform(.01,25,n)
    u=np.sqrt(1-(minimum/(minimum+off))**2)
    exact=(minimum+off)*u/np.arctanh(u)
    tested=[]
    for m,q in zip(minimum,off):
        z=np.array([0.,g.uniform(500,1500),4000.])
        v=m+np.array([g.uniform(26,50),0,g.uniform(26,50)])
        tested.append(channel(z,v,q)[0])
    err=np.abs(exact-tested)
    length=g.uniform(1.5e6,2.6e6,n); t=length/exact
    injected=t+g.normal(0,.5,n)
    d=length/tested
    stats=[int(np.sum(abs(d-x)<=2)) for x in (injected,g.uniform(990,1800,n),g.permutation(injected),injected+1)]
    assert err.max()<1e-6 and stats[0]>=1014 and max(stats[1:3])<=20
    return [seed,float('%.3g'%err.max()),*stats]
def check():
    z=np.array([0,300,600,850,1100,1430,2000.])
    v=np.array([1520,1490,1480,1480,1480,1490,1510.])
    assert channel(z,v,32)==None and channel(z,v*np.nan,2)==None
    assert channel(z,np.sort(v),1)==None
    assert channel(z,v,0)[0]==1480
    assert channel(z,v,10)[1:3]==(300.,1430.)
    for q in [.01,1,7.,10.,15.]:
        out=channel(z,v,q)
        assert np.allclose(out[0],channel(z[-1]-z[::-1],v[::-1],q)[0])
        # Gauss-Legendre integration in arccos(c/turn) and explicit flat section
        x,w=np.polynomial.legendre.leggauss(32); t=1480+q
        X=500*1480/np.sqrt(t**2-1480**2); T=X*t/1480**2
        for a,b,h in [(1480,1490,630),(1490,1520,300),(1490,1510,570)]:
            if a>=t:continue
            hi=np.arccos(a/t);lo=np.arccos(min(b,t)/t)
            cs=np.cos(lo+(hi-lo)*(1+x)/2)
            X+=h*t/(b-a)*(hi-lo)/2*(cs@w)
            T+=h/(b-a)*(hi-lo)/2*((1/cs)@w)
        assert abs(out[0]-X/T)<1e-7
    print("seed, worst speed error, recovered, independent matches, scrambled matches, 1-second impostors")
    with ProcessPoolExecutor(3) as pool:
        for result in pool.map(batch,[172,4321,2026]):print(*result)
if __name__=='__main__':check()
