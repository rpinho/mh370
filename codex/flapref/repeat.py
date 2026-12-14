from classify import *
from bounds import calibration
z={k:v[:,4096:] for k,v in np.load('../trials.npz').items()}
assert z['native'].shape==(6,1024,2)
for fit,test in [('coarse','coarse'),('coarse','daily'),('coarse','spatial'),('coarse','native'),('native','native'),('native','coarse'),('native','extra10')]:
    a=z[fit][:2,:512]; b=z[test][:2,512:]
    print(fit,test,'distinct RNG',np.round(knn(a,b),5),'calibration',np.round(calibration(a,b),5))
for src in ['native','coarse']:
    a=plain(z[src][:2,:512]);b=plain(z[src][:2,512:])
    s=np.random.default_rng(17736)
    print(src,'RNG effects')
    for sd in [1,5,10,20,50,100]:
        print(sd,np.round(noise_score(a,b,s.normal(size=b.shape),sd),5))
rng=np.random.default_rng(625384)
A=dict(np.load('../trials.npz'))
z=A['native'][:2].reshape(-1,2)
# WGS84 distance error relative to Euclidean approximation over actual endpoint span.
i,j=rng.integers(0,len(z),(2,8192));i=np.where(i==j,(j+1)%len(z),i)
a=plain(z)
d=np.linalg.norm(a[i]-a[j],axis=1)
print('AEQD max relative distortion',round(float(np.max(abs(d/geo(z[i],z[j])-1))),7))
assert np.max(abs(d/geo(z[i],z[j])-1))<.001
for k in ['coarse','native']:
    a=A[k][:2]
    y=np.repeat([0,1],512)
    ds=knn(a[:,:512],a[:,512:1024])
    assert ds[1]>.98
    # random label permutations 8192 trials, blocked at 512 each
    b=a[:,512:1024].reshape(-1,2)
    p=binary(np.array([near(g,b)[1] for g in a[:,:512]]))
    shuffled=rng.random((8192,len(y))).argsort(axis=1)
    scores=np.mean(y[shuffled]==p,axis=1)
    print(k,'shuffled assignment mean/max',np.round([scores.mean(),scores.max()],5))
    assert scores.max()<.6 and abs(scores.mean()-.5)<.002
