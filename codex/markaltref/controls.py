import sys
import numpy as np
import model as m
from scipy.interpolate import PchipInterpolator
# Alternate implementation used in controls and post-measurement challenge only.
sys.path.insert(0,'../../markradio15/src')
import fields as alt

rng=np.random.default_rng(1005452)
n=8192
f=PchipInterpolator(m.chart[:,0],m.xy)
q=alt.rotate(np.column_stack((f(m.T)-m.final,m.H)),145)
v=alt.rotate(np.column_stack((f(m.T,1),m.W)),145)
for act,ref in [(m.D,q[:,:2]),(m.U,v[:,:2])]:
    assert np.max(abs(act-ref))<1e-8
for i,name in enumerate(m.models):
    for j,s in enumerate(m.seconds):
        a,b=alt.state(s,name)
        assert np.max(abs(m.S[i,j]-a))<1e-6 and np.max(abs(m.V[i,j]-b))<1e-9
x,y=rng.uniform(90.,95.,n),rng.uniform(-38.,-34.,n)
a=m.predict(x,y)
mismatch=[]
for i,name in enumerate(m.models):
    bt,bf=alt.exact(x,y,np.tile(q,(n,1,1)),np.tile(v,(n,1,1)),name)
    delta=abs(a[:,i]-np.column_stack((bt,bf+m.warm))).max(axis=0)
    mismatch.append(delta)
    assert max(delta)<1e-7
    z=abs(alt.margins(bt)).max(-1)
    assert np.max(abs(m.timing(a)[:,i]-z))<1e-10
print('Max errors against alternate implementation in us,Hz',np.max(mismatch,axis=0))
# Known signed eastward displacement and timing units.
k=rng.choice([-1,1],n)*rng.uniform(.025,5,n)
east,west=m.advance(x,y,90,k*1000)
A=m.first(east,west)-a[:,0,0]
assert np.all((A/k>1)&(A/k<7))
p=rng.uniform(-28,18,(n,2))
# Both timing calibrations pass at sampled mid-range timings.
bt=rng.uniform([18390,18375],[18420,18400],(n,2))
def test(bt,pred):
    z,r=m.slack(np.column_stack((bt,pred))[:,None,:])
    return (z>=0)&(r>=0)
bf=m.observed-p
assert test(bt,bf).all() and not test(bt+120,bf).any() and not test(bt,bf[:,::-1]).any()
assert not test(bt,bf+[47.,0.]).any()
for q in ([-28.,18.],[18.,-28.]):
    pred=np.broadcast_to(m.observed-q,(n,2))
    assert test(bt,pred).all() and not test(bt,pred+[np.sign(q[0])*(-1e-6),0.]).any()
shuffled=np.column_stack((bf[:,0],rng.permutation(bf[:,1])))
print('Injected',n,'all signs recovered, accepted. Reversals, offsets, shifted times rejected.')
print('Deliberate within-gate frequency scramble accepted',test(bt,shuffled).sum(),'/',n)
assert test(bt,shuffled).all()
# Pair swap on the injected locations for independent synthetic measurements.
def shifted(pred):
    return test(bt+pred[:,:2]-a[:,0,:2],bf+pred[:,2:]-a[:,0,2:])
assert shifted(a[:,0]).all()
out=shifted(rng.permutation(a[:,0]))
p=a[:,0].copy()
p[:,[1,3]]=rng.permutation(p[:,[1,3]])
bad=shifted(p)
print('Shuffled source accepted',out.sum(),'shuffled second accepted',bad.sum(),'/',n)
assert out.sum()<.1*n and bad.sum()<.1*n
base=m.predict(m.LON,m.LAT)
z,e=m.timing(base),m.observed-base[:,2:]
assert np.max(abs(np.array([z.max(),e.min(),e.max()])-
    [float(m.fit[k]) for k in ('timing','err_min','err_max')]))<1e-6
print('Frozen anchor matches stored extrema. Max timing and frequency extrema',z.max(),e.min(),e.max())
