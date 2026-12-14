from core import *

rng=np.random.default_rng(2317)
for i in range(128):
    n=int(rng.integers(1,36))
    ts=np.cumsum(rng.integers(1,5,n))
    d=rng.uniform(0,15,(32,n))
    for h in [12,24]:
        assert np.array_equal(metric(d,ts,h),np.c_[brute(d,ts,1),brute(d,ts,h)])
print('4096 irregular samples matched direct enumeration at both separations')

ts=np.arange(31)
null=rng.uniform(11,60,(4096,len(ts)))
for cols,expect in [([0,1],(True,False)),([7,19],(False,True)),([7,18],(False,False)),([9,11],(False,False)),([0,1,26],(True,True)),([], (False,False))]:
    trial=null.copy()
    trial[:,cols]=rng.uniform(.01,.5,(len(trial),len(cols)))
    assert np.all((metric(trial,ts)<cap)==expect)
print('4096 recoveries per planted consecutive, separated and combined type. No false hits in 12288 absence or broken controls')

center=np.array([94.,-34.])
disp=np.vstack(shifts(rng))[:4096]
locs=offset(center,rng.normal(size=(50,2))*22)
ts=np.arange(len(locs))
raw=dist(offset(center,disp),locs)
dense=metric(raw,ts)
assert (dense<cap).any()
assert np.array_equal(dense,measured(center,disp,locs,ts))
print('4096 geodesic offsets agree exactly between prefilter and dense calculation')

# Permute entire family labels, preserving correlated columns and censored ties.
family=rng.uniform(0,12,(8193,15))
m=np.minimum(cap,np.repeat(family,2,axis=1)+rng.uniform(0,.2,(8193,30)))
m[0,:]=5
m[0,7]=0
_,bonf,adj=ranks(m)
assert (bonf[0,7]<.05) and (adj[0,7]<.05)
idx=rng.choice(np.arange(1,len(m)),4096,replace=False)
for col in [0,1,7,25]:
    for j in idx[:12]:
        assert adj[j,col]==(m.min(1)<=m[j,col]).mean()
        assert bonf[j,col]==min(1,30*(m[:,col]<=m[j,col]).mean())
for name,a in [('Bonferroni',bonf),('common minimum',adj)]:
    count=(a[idx].min(1)<=.05).sum()
    print('random-index family',name,count,'of 4096')
    assert count<266
ties=np.full_like(m,cap)
assert all(np.all(x==1.) for x in ranks(ties))
print('all-censored ties returned one, planted unique minimum recovered')
