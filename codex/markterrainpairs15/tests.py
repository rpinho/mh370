from profiles import *
N=4096
rng=np.random.default_rng(208158)
row=np.arange(N)*4+.2
make=lambda x:np.stack((row,np.full(N,x)),axis=1)
p,o,q=map(make,[1.,5.,9.])
base=rng.uniform(-6500,-2000,(N,1))+rng.normal(0,10,(N,1))*np.arange(12)
terrain=np.repeat(base,4,axis=0)
def joint(z,shift=0.):
    return np.minimum(critical(z,p+[shift,0],o+[shift,0]), critical(z,q+[shift,0],o+[shift,0]))
assert np.max(joint(terrain))<1e-8
h=rng.uniform(1,100,(2,N))
for k,col in enumerate((3,7)):
    terrain[::4,col]+=h[k]
    terrain[1::4,col]+=h[k]
    if k==0:assert np.max(joint(terrain))<1e-8
assert np.max(abs(joint(terrain)-2*h.min(axis=0)))<1e-8
assert np.max(joint(terrain,2))<1e-8
terrain[::4,3]=np.nan
assert np.isnan(joint(terrain)).all()
print(N,'plane, single ridge, paired injection, shifted null, missing tests passed')
z=rng.uniform(-5000,-4950,(48,48))
p=rng.uniform(10,37,(N,2))
q=p+rng.uniform(-8,8,p.shape)
a=critical(z,p,q)
b=np.concatenate([dense(z,u,v,n=2048) for u,v in zip(np.split(p,32),np.split(q,32))])
assert (a>=b-1e-7).all()
# Ray grazing at an early grid break can differ materially from point sampling.
assert np.quantile(a-b,.95)<1.
# A constant and any tilted plane added to the surface preserve all thresholds.
i,j=np.indices(z.shape)
assert np.max(abs(a-critical(z+10*i-2*j+300,p,q)))<1e-6
for m in [0,1,2]:
    assert np.max(dense(i*1.+j*2.,p,q,m,n=48))<1e-8
# Compare analytic heights with explicit line tests on independent rough rays.
alt=rng.uniform(10,120,(N,1))
f=np.linspace(0.,1.,257)
r=p[:,None,:]+(q-p)[:,None,:]*f[:,None]
vals=height(z,r)
blocked=np.any(vals[:,1:-1]>(vals[:,0:1]*(1-f)+(vals[:,-1:]+alt)*f)[:,1:-1],axis=1)
assert (blocked==(dense(z,p,q,n=256)>alt[:,0])).all()
assert not (blocked&(a<alt[:,0])).any()
print(N,'rough rays vs 2048 steps, median, p95, max excess m',np.round(np.quantile(a-b,[.5,.95,1]),6))
print(N,'rough rays direct segment disagreement with dense test 0, analytic missed 0')
# Independent check by sampling true interpolation at all grid lines plus
# the interior extremum obtained by fitting each patch at 3 sampled heights.
def referee(z,p,q):
    t=[0.,1.]
    for x,y in zip(p,q):
        if x!=y:
            t.extend((u-x)/(y-x) for u in range(int(min(x,y))+1,int(max(x,y))+1))
    f=np.unique(t)
    val=lambda u:height(z,p[None,:]+(q-p)[None,:]*np.asarray(u)[:,None])
    zf=val(f)
    l,r=f[:-1],f[1:]
    w=r-l
    y=val((l+r)/2)
    # z = z_l + slope*(f-l) + quad*(f-l)^2
    quad=(2*(zf[1:]+zf[:-1])-4*y)/(w*w)
    slope=(zf[1:]-zf[:-1])/w-quad*w
    intercept=zf[:-1]-slope*l+quad*l*l-zf[0]
    s=(intercept<0)&(quad<0)
    g=np.sqrt(intercept[s]/quad[s])
    g=g[(g>l[s])&(g<r[s])]
    u=np.r_[f[1:],g]
    return max(slope[0],np.max((val(u)-zf[0])/u))+zf[0]-zf[-1]
independent=np.array([referee(z,u,v) for u,v in zip(p,q)])
print('Independent patch fit max error m',round(abs(independent-a).max(),8))
assert np.max(abs(independent-a))<1e-5
