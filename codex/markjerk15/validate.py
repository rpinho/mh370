from fit import *
from scipy.integrate import quad
rng=np.random.default_rng(157001)
N=4096
# Synthetic continuous controls, fixed-order projected jets vs explicit convolution.
for r in [2,3]:
    dt=rng.uniform(.02,.14,(N,18))
    t=np.c_[np.zeros(N),np.cumsum(dt,axis=1)]
    init=rng.normal(size=(N,r))
    u=rng.uniform(-8,8,(N,18))
    x=init.copy()
    for j in range(18):
        state=np.c_[x,u[:,j]]
        for d in range(r):
            x[:,d]=sum(state[:,q]*dt[:,j]**(q-d)/factorial(q-d) for q in range(d,r+1))
    T=t[:,-1]
    for d in range(r):
        independent=sum(init[:,q]*T**(q-d)/factorial(q-d) for q in range(d,r))
        independent+=np.sum(u*((T[:,None]-t[:,:-1])**(r-d)-(T[:,None]-t[:,1:])**(r-d)),axis=1)/factorial(r-d)
        assert np.max(abs(independent-x[:,d]))<1e-10
    # A constant rth derivative attains the rth-difference lower bound.
    grid=np.arange(r+1,dtype=float)
    from math import comb
    weights=np.array([(-1)**(r-i)*comb(r,i) for i in range(r+1)])
    fact=rng.uniform(.01,15,N)
    polynomial=np.stack([sum(init[:,d]*q**d/factorial(d) for d in range(r)) for q in grid],axis=1)
    blanks=polynomial@weights
    assert np.max(abs(blanks))<1e-10
    injected=polynomial+fact[:,None]*grid**r/factorial(r)
    assert np.max(abs(injected@weights-fact))<1e-10
    shuffled=np.roll(injected,1,axis=1)@weights
    assert np.sum(abs(shuffled-fact)>1e-5)>4000
    rows=[([(i,0,np.sign(-k))],-(grid[i]**r/factorial(r))*np.sign(k)) for i,k in enumerate(weights)]
    # Use synthetic ints for the drift term; exactly zero polynomial moments here.
    val,drift=certificate(grid,np.arange(299,299+r),r,rows,abs(weights))
    assert abs(val-1)<1.e-10 and drift<1.e-10
    print('Order',r,N,'exact injections, null polynomials, scrambles and independent integrations')
worst=0.
for a,b,c in rng.normal(size=(N,3)):
    zeros=np.roots([c,b,a])
    roots=[float(x.real) for x in zeros if abs(x.imag)<1.e-10 and 0<x.real<1]
    refint=quad(lambda v:abs(a+b*v+c*v*v),0,1,points=roots)[0]
    worst=max(worst,abs(refint-integral(a,b,c)))
assert worst<1e-11
print('Dual polynomial absolute integral',N,'maximum discrepancy',round(worst,14))
# End-to-end LP checks. The highest degree term is forced by the rth
# unit-spaced difference and is attainable by the polynomial itself.
original=base[:,2].copy()
try:
    x=np.arange(len(base))-308.
    for r in [2,3]:
        for value in [-3.,-.25,0.,.5,2.5]:
            base[:,2]=11000.-65*x+value*x**r/factorial(r)
            grid,ints,states,upper,lower,_=challenge(r,16,False,0.,None,0)
            assert abs(upper-abs(value))<1e-6 and lower<=abs(value)+1e-7 and upper-lower<.001
finally:
    base[:,2]=original
print('10 full polynomial LP controls recovered known derivative extrema')
