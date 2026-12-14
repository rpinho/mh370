import numpy as np
from scipy.ndimage import label
from components import labels
from dyads import pack,count,centers,headings,N,target,similar,vec,pairs,scales
rnd=np.random.default_rng(245991)
def reference(x,diag,sites):
    lab,k=label(x==0,structure=np.ones((3,3)) if diag else None)
    out=[]
    for j in range(1,k+1):
        y,x=np.nonzero(lab==j)
        tag=sum((lab[r,c]==j)<<i for i,(r,c) in enumerate(sites))
        edge=min(x)==0 or min(y)==0 or max(x)+1==lab.shape[1] or max(y)+1==lab.shape[0]
        out.append([len(y),edge,tag,x.mean()+.5,y.mean()+.5,x.var()+1/12,y.var()+1/12,
               ((x-x.mean())*(y-y.mean())).mean()])
    return np.asarray(out).reshape(-1,8)
def normal(z):
    return z[np.lexsort(np.round(z.T,7))]
for i in range(N):
    x=(rnd.random(tuple(rnd.integers(4,13,2)))<rnd.random()).astype('u1')
    if i==0:x=np.eye(6,dtype='u1')^1
    sites=rnd.integers((0,0),x.shape,size=(4,2),dtype='i4')
    for diag,m in enumerate(labels(x.shape,[x[:2],x[2:]],sites)):
        np.testing.assert_allclose(normal(m),normal(reference(x,diag,sites)),atol=1e-8)
print('dual topology run comparisons',2*N)
def direct(d,a,x,y):
    ans=np.zeros((9,8),int)
    seen=set()
    for t,b,e,s in zip(d,a,x,y):
        for j,u in enumerate(centers):
            if u-150<=t<u+150:
                for k,v in enumerate(headings):
                    if (b-v+22.5)%180<45:seen.add((j,k,e//10000,s//10000))
    for j,k,_,_ in seen:ans[j,k]+=1
    return ans.ravel()
def check(*args):
    v=count(*pack(*args))
    assert np.array_equal(v,direct(*args))
    return v
check(np.arange(100,1601,150),np.arange(11)*22.5+10,np.zeros(11),np.zeros(11))
# Independent vectors planted in separate midpoint blocks, with size decoys.
stats=[]
for seed in (99142,8212):
    rnd=np.random.default_rng(seed)
    for i in range(N//2):
        en=np.column_stack([np.arange(1,11)*14000+2000,rnd.uniform(2500,195000,10)])
        d=rnd.uniform(720,980,10)
        ang=rnd.uniform(126,164,10)
        samples=[]
        for a in (ang,rnd.uniform(0,180,10)):
            sx,sy=scales(-33-en[:,1]/111000)
            p=np.deg2rad(a)
            xy=d[:,None]*np.column_stack([np.sin(p)*92000/sx,-np.cos(p)*111000/sy])
            loc=np.vstack([en-xy*.5,en+xy*.5])
            ii,jj=pairs(loc,2500)
            diff=np.r_[np.full(10,120),np.full(9,145),220]
            sel=similar(diff,ii,jj)
            assert sel.sum()==9
            dv=vec(loc,ii[sel],jj[sel],-33)
            samples.append(check(*dv))
        stats.append([samples[0][target],samples[1][target],samples[1].max()])
st=np.array(stats)
print('full target injection (9/9), scrambled target and scrambled family reaching 9',
      (st==9).sum(0))
print('scramble target mean',st[:,1].mean())
assert st[:,0].min()==9 and (st[:,2]==9).mean()<.01
