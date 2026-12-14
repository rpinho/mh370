import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
def groups(flags,bit,diag):
    # Runs [x0,x1). Connect overlapping adjacent rows, allowing a corner only on the outer pass.
    chunks=[];e=[];f=[];base=0;prev=0;last=np.empty((0,2),'i4')
    H,W=flags.shape
    for y,row in enumerate(flags):
        v=np.flatnonzero(np.diff((row&bit)==0,prepend=False,append=False)).astype('i4').reshape(-1,2)
        if len(v):
            chunks.append(np.column_stack((np.full(len(v),y,'i4'),v)))
            if prev:
                l=last[:,1].searchsorted(v[:,0],side='left' if diag else 'right')
                u=last[:,0].searchsorted(v[:,1],side='right' if diag else 'left')
                count=u-l
                if count.sum():
                    e.append(np.repeat(np.arange(base,base+len(v),dtype='i4'),count))
                    f.append((base-prev+np.arange(count.sum())+np.repeat(l-np.cumsum(count)+count,count)).astype('i4'))
        base+=len(v);last=v;prev=len(v)
    if not base:return np.empty((0,4),'i4'),np.zeros(1,bool)
    e=np.concatenate(e) if e else np.empty(0,'i4')
    f=np.concatenate(f) if f else np.empty(0,'i4')
    G=coo_matrix((np.ones(len(f),'u1'),(e,f)),shape=(base,base)).tocsr()
    n,labels=connected_components(G,directed=False)
    runs=np.column_stack((labels+1,np.vstack(chunks)))
    ids,y,x0,x1=runs.T
    rim=np.zeros(n+1,bool)
    rim[ids[(y==0)|(y==H-1)|(x0==0)|(x1==W)]]=True
    return runs,rim
def lookup(runs,pts):
    v=runs[:,1].astype('i8')*100000+runs[:,2]
    i=np.searchsorted(v,pts[:,0].astype('i8')*100000+pts[:,1],side='right')-1
    assert np.all((i>=0)&(runs[i,1]==pts[:,0])&(runs[i,2]<=pts[:,1])&(runs[i,3]>pts[:,1]))
    return runs[i,0]
def test():
    from scipy.ndimage import label
    rng=np.random.default_rng(88391)
    for i in range(4096):
        q=(rng.random(rng.integers(1,17,2))<rng.random()).astype('u1')
        diag=i%2
        r,edge=groups(q,1,diag)
        w,n=label(q==0,structure=np.ones((3,3))if diag else None)
        assert len(edge)==n+1
        a=np.zeros_like(w)
        for k,y,b,c in r:a[y,b:c]=k
        assert np.array_equal(a,w)
        if n:assert np.array_equal(lookup(r,r[:,1:3]),r[:,0])
        ref=np.zeros(n+1,bool)
        for row in [w[0],w[-1],w[:,0],w[:,-1]]:ref[row]=1
        assert np.array_equal(ref[1:],edge[1:])
    print('4096 independent connectivity tests passed')
if __name__=='__main__':test()
