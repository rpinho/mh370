from challenge import base,burst
from field import *
from scipy.interpolate import PPoly
import ctypes as ct
from tests import check
import sys
baseend=504.3699473707138
def Scurve(z):
    x=np.clip(z,0.,1.)
    return x*x*(3.-2*x),6*x*(1.-x)
def bump(t,a,b,c):
    u,du=Scurve((t-a)/(b-a));v,dv=Scurve((t-b)/(c-b))
    return u-v,du/(b-a)-dv/(c-b)
@lru_cache(None)
def setup():
    _,before,p,stop=base('steeptime2')
    z=np.load('steeptime2.npz')
    time=z['t'];rate=z['U'][0]
    fn=PPoly(np.array([np.diff(rate)/np.diff(time)*.5,rate[:-1],np.zeros(len(rate)-1)]),time)
    fn.c[2]=p(C)[0]/d+np.r_[0.,np.cumsum((rate[1:]+rate[:-1])*.5*np.diff(time))][:-1]
    return before,p,fn,fn.derivative(),time,z['U'][1]*30
def late(t):
    # Time dilation in the first 36 s after the transition.
    q=np.clip((t-C)/36.,0,1)
    return t-.075*(t-C)*(1-q)**2,1-.075*(1-q)*(1-3*q)
def shapes(t,end):
    before,old,fn,diff,time,bk=setup()
    angles=np.zeros((len(t),3,8))
    a=angles[:,:,0]
    early=t<C
    if np.any(early):a[early]=np.array([old(i) for i in t[early]])/d
    post=~early
    # Slower middle schedule for additional-time diagnostics. Earliest changes after 50 s.
    warm=max(0.,end-baseend)
    q,dq=Scurve((t-50)/(400+warm))
    r=t-warm*q
    dr=1.-warm*dq/(400+warm)
    tt,dt=late(r)
    a[post,0]=fn(np.clip(tt[post],C,470))
    a[post,1]=diff(np.clip(tt[post],C,470))*dt[post]*dr[post]
    a[post,2]=np.interp(r[post],time,bk)
    a[r>=470,0]=.05;a[r>=470,1:]=0.
    # Smooth bank taper at 460--470 to avoid a reset.
    a[:,2]*=1.-Scurve((r-460)/10)[0]
    vals,rates=Scurve((t-end+19)/19)
    a[:,0]+=6.95*vals;a[:,1]+=6.95*rates/19
    z,dz=Scurve((t+120)/12)
    q,dq=Scurve((t+20)/20)
    angles[:,0,1]=z-q;angles[:,1,1]=dz/12-dq/20
    for j,(lo,mid,hi) in enumerate([(12,45,150),(45,150,280),(150,280,380),(280,380,435),(380,435,460)]):
        z,dz=bump(r,lo,mid,hi)
        angles[:,0,j+2]=z;angles[:,1,j+2]=dz*dr
    angles[:,2,-1]=bump(t,18,31,58)[0]
    return angles*d
def profile(x,end):
    b=shapes(np.array([0.,T]),end)
    def p(t):return tuple((shapes(np.array([float(t)]),end)@np.r_[1.,x])[0])
    return p
def gates():
    check()
    rng=np.random.default_rng(9046)
    n=4096
    t=rng.uniform(-120,501,n);x=rng.uniform(-.2,.2,(n,8));x[:,0]=1.
    def calc(t):return np.einsum('ijk,ik->ij',shapes(t,501),x)
    a=calc(t)
    diff=(calc(t+1e-5)-calc(t-1e-5))/(2e-5)
    worst=np.max(abs(diff[:,0]-a[:,1]))
    perm=np.roll(a[:,0],1)
    neg=np.sum(abs(perm-a[:,0])<1e-10)
    # Compare shuffled only where the baseline is not forced flat.
    idx=np.abs(a[:,1])>.00001
    neg=np.sum(abs(perm[idx]-a[idx,0])<1e-10)
    print('profile gates',n,worst,int(neg),int(idx.sum()),flush=True)
    assert worst<1e-6 and neg<8
    for end in [501,baseend,580]:
        matrix=shapes(np.array([-120.,0.,T,end]),end)/d
        assert abs(matrix[-1,0,0]-7)<1e-9 and np.max(abs(matrix[:,:,1:]))==0
        assert np.max(abs(matrix[-1,1:]))<1e-9
if __name__=='__main__':gates()
