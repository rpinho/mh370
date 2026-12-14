from engine import *
from scipy.ndimage import label,generate_binary_structure
rng=np.random.default_rng(66277)
for k in range(4096):
    a=(rng.random((13,19))>rng.uniform(.1,.95)).astype('uint16')
    lab=Labels(*a.shape)
    j=rng.integers(1,len(a))
    lab.feed(a[:j]);lab.feed(a[j:])
    assert lab.hist()[0]==(a==0).sum()
    for rank,x in enumerate(lab.lookup(*np.indices(a.shape)),1):
        expected,n=label(a==0,generate_binary_structure(2,rank))
        outside=np.unique(np.r_[expected[0],expected[-1],expected[:,0],expected[:,-1]])
        expected[np.isin(expected,outside)&(a==0)]=-1
        assert np.array_equal(expected==-1,x==1) and np.array_equal(x==0,a>0)
        # Compare partitions, allowing different label numbering
        m,n=np.unique(x,return_index=True)
        forward=expected.ravel()[n]
        assert len(np.unique(forward))==len(m)
        assert np.array_equal(forward[np.searchsorted(m,x)],expected)
print('4096 full-mask streaming component checks matched independent labeling at 4 and 8 connectivity')
z=np.array([[1,1,1,1],[1,1,0,0],[0,0,0,0],[0,1,1,1]],bool)
v=np.ones_like(z);v[0,0]=False
assert np.array_equal(spans(z,v,np.array([[0,4]])),[4,3,1,2,0])
assert np.array_equal(spans(z,v,np.array([[1,4]])),[4,4,0,3,2])
i,j,k=runs(z)
assert np.array_equal(k-j,[4,2,3])
print('verified partial strips, complete crossings and row-edge run splitting')
# Synthetic positive stripes blocked on a fraction of pixels, with random exterior cells
line,mid,q,rest=masks((np.arange(640)+.5)/640)
protect=line|mid
assert [line.sum(),mid.sum(),q.sum(),rest.sum()]==[40,40,80,480]
rates=[]
for k in range(64):
    r=rng.uniform(size=(64,12,640))
    valid=rng.uniform(size=r.shape)>.15
    def diff(z):
        def rate(b):return ((z&valid)[:,:,b].sum((1,2))/valid[:,:,b].sum((1,2)))
        return rate(~protect)-rate(protect)
    z=r<np.where(protect,.01,.20)
    scrambled=np.take_along_axis(z,np.argsort(rng.random(size=r.shape),axis=2),axis=2)
    rates.extend(zip(diff(z),diff(scrambled),diff(r<.2)))
rates=np.array(rates)
print('4096 signed depletion >.1 planted, shuffled, null',(rates>.1).sum(0))
assert (rates[:,0]>.1).all() and not (rates[:,1:]>.1).any()
