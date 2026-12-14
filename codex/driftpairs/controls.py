"""Synthetic gates, no real region or source coordinates."""
import numpy as np,sys
from scipy.interpolate import RegularGridInterpolator
from drift import Grid,integrate,sample
def check():
    r=np.random.default_rng(1781)
    t=np.array([-3.,0.,2.,5.,20.,130.]);x=np.arange(-30.,31.);y=np.arange(-20.,21.)
    dims=(len(t),len(y),len(x),2)
    fields=[r.normal(size=dims).astype('f')*s for s in (.15,5)]
    a,w=[Grid(x,y,t,f)for f in fields]
    ref=[RegularGridInterpolator((t,y,x),f) for f in fields]
    m=4096
    starts=r.uniform(-10,10,(m,2))
    days=r.uniform(0,130,m)
    expected=ref[0](np.column_stack([days,starts[:,1],starts[:,0]]))
    dif=np.abs(expected-np.array([sample(a,d,*p)[1]for p,d in zip(starts,days)])).max()
    assert dif<1e-12
    def velocity(d,p):
        q=np.column_stack([np.full(m,d),p[:,1],p[:,0]])
        u=ref[0](q);wind=ref[1](q)
        b=np.deg2rad(20);rot=np.array([[np.cos(b),np.sin(b)],[-np.sin(b),np.cos(b)]])
        flow=u+.012*(wind@rot)
        flow[:,0]/=np.cos(np.deg2rad(p[:,1]))
        return flow/111195.0802335329
    p=starts.copy()
    for dt in np.arange(0,3,.25):
        v=velocity(dt,p)
        p+=21600*velocity(dt+.125,p+10800*v)
    observed=integrate((a,w),starts,3,theta=20,frac=.012)
    worst=np.abs(observed[:,:2]-p).max()
    assert worst<1e-11
    print('Independent scipy comparison',m,'queries and 12-step tracks, max field and degree errors',format(dif,'.2g'),format(worst,'.2g'))
    zero=np.zeros(dims,'f')
    still=Grid(x,y,t,zero.copy())
    east=zero.copy();east[...,0]=.1;g=Grid(x,y,t,east)
    count=8192
    direct=r.uniform(-.2,.2,(count,2))
    miss=direct+[0,2.]
    null=r.uniform(-2,2,(count*2,2))
    # A known artificial current carries the first source into the destination only.
    def score(z):
        traj=integrate((g,still),z,120,regions=[(8,0,120)],h=1,k=25,seed=239)
        assert np.all(traj[:,3]==0)
        return traj[:,4:7]<100
    injected=score(np.vstack([direct,miss])).reshape(2,count,3)
    tp,fp=injected[:,:,0].mean(axis=1)
    assert tp>.99 and fp<.01 and not injected[0,:,1].any() and injected[0,:,2].all()
    shuffled=r.permutation(injected[:,:,0].reshape(-1)).reshape(2,count)
    randoms=score(null)[:,0].reshape(2,count)
    gap=lambda z:abs(np.diff(z.mean(axis=1))[0])
    assert gap(shuffled)<.03 and gap(randoms)<.03
    print('8192 pairs per group. Injected hit fractions',tp,fp,'null gap',gap(randoms),'scramble gap',gap(shuffled))
    free=integrate((still,still),np.zeros((count,2)),2,k=100)
    disp=free[:,:2]*111195.0802335329
    ratio=disp.var(axis=0)/(2*100*2*86400)
    assert np.max(abs(ratio-1))<.05 and max(abs(disp.mean(axis=0)))<200
    assert np.array_equal(free,integrate((still,still),np.zeros((count,2)),2,k=100))
    print('Diffusion variance vs 2Kt',ratio)
    dry=east.copy();dry[:,:,31,:]=np.nan
    coast=Grid(x,y,t,dry)
    killed=integrate((coast,still),np.array([[0,0],[29.,1]]),120,regions=[(8,0,120)])
    assert killed[:,3].tolist()==[2,1] and killed[0,4]>800 and killed[0,2]<8
    assert abs(sample(coast,3,.45,0)[1][0]-.1)<1e-6 and sample(coast,3,.55,0)[0]==2
    assert sample(coast,-4,0,0)[0]==1 and sample(coast,131,0,0)[0]==1
    assert sample(g,130,0,0)[0]==0
    print('Mask, boundary, timing and seed regressions passed')
if __name__=='__main__':check()
