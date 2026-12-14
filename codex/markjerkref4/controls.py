from model import *
rng=np.random.default_rng(2727)
# Exact subcell integration of piecewise constant jerk.
def steps(h,v,a,j,dt):
    return h+dt*v+dt**2*a/2+dt**3*j/6,v+dt*a+dt**2*j/2,a+dt*j
def test_moments():
    n=8192
    a,v,h=rng.uniform(-5,5,(3,n))
    j=rng.uniform(.1,8,n)
    dt=rng.uniform(.05,1,n)
    b,w,g=a,v,h
    for i in range(12):
        z=j*rng.choice([-1,1],n)
        g,w,b=steps(g,w,b,z,dt/12)
    def check(g,w,b):
        A=b-a
        V=w-v-dt*(a+b)/2
        Y=g-h-dt*(w+v)/2+dt**2*A/12
        return (abs(A)<=j*dt+1e-11)&(abs(V)<=j*dt**2*(1-(A/(j*dt))**2)/4+1e-11)&(abs(Y)<=K*j*dt**3+1e-11)
    assert check(g,w,b).all()
    assert not check(g+K*j*dt**3*3,w,b).any()
    bad=np.roll(g,1)
    assert check(bad,w,b).sum()<100
    print('subcell moment injections',n,'shifted height survivors',check(bad,w,b).sum())
def test_future():
    for k in range(4096):
        y=rng.uniform([100,-100,LO],[180,-25,HI])
        J=rng.choice(JLIST)
        L=rng.uniform(0,2)
        b,t,d=future(y,J,L)
        h,v,a=y
        h,v,a=steps(h,v,a,0,min(t,L))
        r=max(0.,min((HI-a)/J,t-L))
        h,v,a=steps(h,v,a,J,r)
        h,v,a=steps(h,v,a,0,max(t-L-r,0))
        assert abs(h-b)<1e-8 and abs(v)<1e-8
        y1=rng.uniform([100,-100,LO],[180,-25,HI])
        assert future(y1,J,L)[0]<=b+d@(y1-y)+1e-8
    print('4096 continuation branch integration and supporting planes pass')
def test_LP():
    for i in range(24):
        J=rng.choice(JLIST[:6]);h,v,a=180,-70,4
        H=[h]
        for j in range(5):
            h,v,a=steps(h,v,a,rng.uniform(-.5,.5)*J,1)
            H.append(h)
        lim1,_=Model(H,0,J,2,False).limits()
        lim2,_=Model(H,0,J,2,True).limits()
        for l in (lim1,lim2):assert l[0]-1e-6<=v<=l[1]+1e-6 and l[2]-1e-6<=a<=l[3]+1e-6
        assert Model(H[::-1][::2]+[1e5],0,J,2,True).limits() is None
    print('24 synthetic LP pairs incl. inconsistent height controls')
test_moments();test_future();test_LP()
