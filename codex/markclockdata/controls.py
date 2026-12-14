import numpy as np
rng=np.random.default_rng(6704381)
N=8192
def interval(residual):
    return np.max(residual,axis=-1)-.5,np.min(residual,axis=-1)+.5
def margin(residual):
    l,r=interval(residual)
    return np.maximum((l-r)/2,0.)
def crossing(x):
    d=abs(x[:,0]-x[:,1])
    return np.maximum(d-1,0.)/2
def checks():
    a,b=rng.uniform(-150,150,(2,N,2))
    common=rng.uniform(17,130,(N,1))
    freq=np.round(a+common)
    z=freq-a
    lo,hi=interval(z)
    assert np.all((common.ravel()>=lo)&(common.ravel()<=hi))
    assert np.max(abs((freq.mean(1)-a.mean(1))-common.ravel()))<.5
    for trial in (freq,freq[:,::-1],freq+[0,3],freq+[3,3]):
        y=trial-a
        assert np.max(abs(margin(y)-crossing(y)))<1e-10
        mid=(np.min(y,axis=1)+np.max(y,axis=1))/2
        assert np.all(np.max(abs(y-mid[:,None]),axis=1)<=.5+margin(y)+1e-10)
    assert not np.any(margin(z+[0,3])<1e-8)
    assert np.max(abs(margin(z+[3,3])))==0
    # Scramble the second epoch with and without an unrelated baseline/clock.
    shuffled=np.column_stack([freq[:,0],rng.permutation(freq[:,1])])
    count=np.sum(margin(shuffled-a)<1e-8)
    assert count<.05*N
    # Common offset vs independently unknown shared bias: exact equivalence.
    shift=rng.uniform(-10,10,(N,1))
    assert np.array_equal(freq,np.round((a-shift)+(common+shift)))
    # Duplicating the first epoch never shrinks the compatible interval.
    assert np.array_equal(interval(z),interval(z[:,[0,0,0,0,1]]))
    # Minimum Lipschitz slope after rounding.
    dt=rng.uniform(.001,10,N)
    x=rng.uniform(-4,4,N)
    observed=np.round(common+np.stack([x*0,x*dt],axis=1))
    assert np.all(crossing(observed)*2/dt<=abs(x)+1e-7)
    # 8-s pair selection via brute force vs sorted binary search including ties.
    times=rng.integers(0,30000,(N,6))
    t=np.sort(times,axis=1)
    delta=t[:,None,:]-t[:,:,None]
    fast=((delta>=6000)&(delta<=10000)).sum(axis=(1,2))
    slow=np.array([(np.searchsorted(v,v+10000,'right')-np.searchsorted(v,v+6000)).sum() for v in t])
    assert np.array_equal(fast,slow)
    shuffled=times[:,rng.permutation(6)]
    assert np.array_equal(t,np.sort(shuffled,axis=1))
    print('Injected pairs',N,'all recovered. One-sided +3 Hz all rejected, common +3 Hz all feasible.')
    print('Shuffled second readings feasible',count,'/',N)
    print('Duplicate invariance, unknown-bias cancellation, linear trend bound, time scrambling and pair counts verified.')
if __name__=='__main__':checks()
