from field import *
from gates import run
def check():
    run()
    r=np.random.default_rng(31713)
    Z=np.array([25,700,1300,2400,3600,5000,7200,8500,10400,11800,13600])
    a=np.empty((3,11,23,7,4))
    def fake(t,x,y,h):
        return [250+.001*h,(x-91)*(y+32)+.002*h+t*.01,-.001*h+(x-93)*t*.002]
    for i in range(3):
        for j,y in enumerate(np.arange(15,-42.5,-2.5)):
            for k,x in enumerate(np.arange(85,102.5,2.5)):
                z=Z+.14*y-.4*(x-90)+i
                a[i,:,j,k,0]=z
                a[i,:,j,k,1:]=np.array(fake((i-1)*21600-UTC,x,y,z)).T
    f=from_grid(a)
    N=4096
    z=r.uniform([-120,87,-38,100,-.002,-.002,-80],[600,98,-32,11800,.002,.002,20],(N,7))
    y=[];p=[];g1=[];g2=[]
    for t,x,b,h,u,v,w in z:
        y.append(fake(t,x,b,h));p.append(f(t,x,b,h)[1:])
        g1.append([(b+32)*u+(x-91)*v+.002*w+.01,-.001*w+(x-93)*.002+t*.002*u])
        g2.append(f(t,x,b,h,(u,v,w)))
    e=np.max(abs(np.subtract(p,y)));de=np.max(abs(np.subtract(g1,g2)))
    fail=sum(np.max(abs(r.permutation(p)-y),axis=1)<.0001)
    assert e<1e-8 and de<1e-10 and fail<10
    print('weather gates',N,e,de,fail)
    for prod in ['R1','R2']:
        at=met(prod)
        for t,x,b,h,u,v,w in z[::16]:
            diff=(np.subtract(at(t+.0001,x+u*.0001,b+v*.0001,h+w*.0001)[2:],at(t,x,b,h)[2:])/.0001)
            assert np.max(abs(diff-at(t,x,b,h,(u,v,w))))<1e-5
if __name__=='__main__':check()
