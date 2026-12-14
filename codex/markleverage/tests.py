from solve import *
from itertools import product
rng=np.random.default_rng(121497)
bits=np.array(list(product([0,1],repeat=8)))
for i in range(4096):
    v=rng.normal(size=8)
    need=rng.uniform(0,4)
    ids=bits[(bits@v)>need]
    ans=fewest(v,need)
    if not len(ids):assert ans is None
    else:
        chosen,gain,prev=ans
        assert len(chosen)==ids.sum(1).min() and prev<=need<gain
    a=rng.normal(size=(5,4))
    w=square(a,need)
    brute=[max(a[p:p+k,q:q+k].sum() for p in range(6-k) for q in range(5-k)) for k in range(1,5)]
    valid=[k+1 for k,x in enumerate(brute) if x>need]
    assert (w is None)==(not valid)
    if w is not None:
        (p,q,k),gain,prev=w
        assert k==valid[0] and abs(brute[k-1]-gain)<1e-12 and prev<=need<gain
    # Worst outside assignment for a fixed inside subset, checked exhaustively.
    chosen=rng.integers(0,2,size=8).astype(bool)
    worst=(np.maximum(bits,chosen)@v).min()
    assert abs(worst-(v.clip(max=0).sum()+v[chosen].clip(min=0).sum()))<1e-10
n=4096
a=rng.normal(size=(n,7,8))*.01
i,j=rng.integers(0,7,n),rng.integers(0,8,n)
a[np.arange(n),i,j]=10
assert all(square(b,8)[0]==(u,v,1) for b,u,v in zip(a,i,j))
assert all(square(b,8)[0]!=(u,v,1) for b,u,v in zip(np.roll(a,1,axis=1),i,j))
assert all(square(-b,8) is None for b in a)
assert fewest(np.array([1.,1.]),1)[0].size==2
assert square(np.array([[1.]]),1.) is None
print('4096 exhaustive rank, square, adverse assignments and 4096 planted / sign / location controls passed')
