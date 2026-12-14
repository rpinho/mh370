from inputs import *
rng=np.random.default_rng(87212)
n=4096
x=rng.uniform(g.d[0],g.d[-1],n)
z=rng.uniform(-82,82,n)
ix=binids(x)
assert np.array_equal(ix,((x-g.d[0])/2).astype(int))
assert np.array_equal(binids(np.r_[g.d[0]-1,g.d[0],g.d[-1],g.d[-1]+1]),[110,0,109,110])
# Known single-cell events embedded in the full finite grid.
target=rng.integers(430,size=n)
planted=np.zeros((430,n))
planted[target,np.arange(n)]=1
expected=np.histogram2d(g.s[target]+1,x,bins=(g.s,g.d))[0]
assert np.array_equal(scatter(planted,ix),expected)
assert scatter(planted,binids(x+221)).sum()==0
assert not np.array_equal(scatter(planted,np.roll(ix,1)),expected)
assert not np.array_equal(scatter(planted[:,::-1],ix),expected)
# Signed translation by exact cell multiples including clipped support.
unit=np.arange(-40,41)
exact=shifted(unit*2.)
for i,k in enumerate(unit):
    start,stop=max(0,k),min(430,430+k)
    assert np.array_equal(exact[start:stop,i],w[start-k:stop-k])
# Independent CDF integration via explicit mapping of random quantiles to s+offset.
from scipy.special import ndtri
u=rng.uniform(0,1,n)
m=rng.choice(3,n,p=[.45,.4,.15])
source=np.asarray(mu)[m]+np.array([.4,.85,.35])[m]*ndtri(u)
absolute=np.interp(source,g.la,g.dist)+z
r=np.searchsorted(g.s,absolute)-1
valid=(r>=0)&(r<430)
assert valid.sum()>3500
assert np.array_equal(valid,(absolute>=g.s[0])&(absolute<g.s[-1]))
print("translation on-grid and off-grid",valid.sum(),(~valid).sum())
r,z,source=r[valid],z[valid],source[valid]
a=np.interp(g.s[r]-z,g.dist,g.la)
b=np.interp(g.s[r+1]-z,g.dist,g.la)
assert ((a<=source)&(source<b)).all()
assert np.allclose(cdf(b)-cdf(a),shifted(z)[r,np.arange(len(z))],atol=1e-14)
wrong=np.interp(source,g.la,g.dist)-z
assert ((np.searchsorted(g.s,wrong)-1)==r).mean()<.02
# Partition on pre-shift latitude must redistribute without replication.
assert np.max(abs(sum(shifted(z[:50],np.full(50,lat)) for lat in sites)-shifted(z[:50])))<1e-14
for name in ('paired','crossed'):
    p=load(name)
    h=np.histogram(p['across_nm'],g.d)[0]/len(p)
    assert np.max(abs(scatter(shifted(0*p['across_nm']),binids(p['across_nm']))/len(p)-np.outer(w,h)))<1e-14
print('4096 planted points and 4096 random signed translations passed. Wrong signs recovered',((np.searchsorted(g.s,wrong)-1)==r).sum())
