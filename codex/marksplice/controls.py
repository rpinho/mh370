from splice import *
rng=np.random.default_rng(3611)
n=8192
S=rng.uniform(-120,120,(n,4));J=rng.uniform(-15,15,n)
for d in [1/4,1/16,1/32,.027,.00425]:
    dt=np.repeat(d,n)
    y=quadrature(S,dt,J)
    f,r=coeff(d)
    def err(Y):return np.max(abs(S@f.T+np.column_stack((Y,J))@r.T),axis=1)
    assert err(y).max()<2e-12
    assert err(np.roll(y,1,axis=0)).min()>1e-5
    z=quadrature(S,dt*1.01,J)
    assert err(z).min()>1e-7
print(n,'controls at five timesteps successful, shuffled and mistimed copies rejected')
for i in range(16):
    h=np.zeros(4);X=np.zeros((13,5));X[:,0]=np.arange(13)/4
    X[0,1:]=rng.uniform(-1,1,4)
    for k in range(12):
        u=rng.uniform(-1,1,1)
        X[k+1,4]=u[0]
        X[k+1,1:4]=quadrature(X[k:k+1,1:],np.array([.25]),u)[0]
    data=X[::4,1].copy()
    p=fit(X[0],X[-1],data,4,6.)
    assert p is not None and np.max(abs(p[:,4]))<1.000001
    data[1]+=500
    assert fit(X[0],X[-1],data,4,6.) is None
print('16 feasible bridges, 16 infeasible height injections')
# Saturated ramps with known admissible start acceleration. Compare the analytic
# envelope with direct midpoint-weighted Simpson quadrature over each side.
from exact import envelope,F
for ix in range(4096):
    a=F(int(rng.integers(-6000,6000)),1000)
    d=F(int(rng.integers(10,1000)),1000)
    J=F(int(rng.integers(1,6000)),100)
    r=min(d,(6-a)/J)
    def s(x):return 2*(d-x)*min(a+J*x,F(6))/d**2
    def integ(x,y):return (y-x)*(s(x)+4*s((x+y)/2)+s(y))/6
    assert integ(F(0),r)+integ(r,d)==envelope(a,d,J)
print('4096 exact ramp quadratures matched')
