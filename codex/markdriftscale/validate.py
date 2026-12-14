from shared import *
rng=np.random.default_rng(1250803);n=8192
s=rng.uniform(0,along[-1],n)
x,y,a=line(s)
loc=trial(x,y,a)
for col,(km,sign) in enumerate([(125,-1),(125,1),(500,-1),(500,1)],1):
    f,_,d=geo.inv(x,y,*loc[:,col].T)
    assert np.max(abs(d-km*1000))<1e-6 and np.min(sign*np.cos(np.deg2rad(f-a)))>.999999
    length=np.linalg.norm(chord(x,y)-chord(*loc[:,col].T),axis=1)
    assert np.max(abs(length/km-1))<.0003
print('WGS84 offset sign, meter scale and Cartesian controls passed',n)
for dy in [0,1]:
    for dx in [0,1]:
        g=grid(dy,dx)
        i=g.coords_to_cell(loc[:,:,1],loc[:,:,0])
        j=(np.searchsorted(g.lat_edges,loc[:,:,1],side='right')-1)*g.nlon+np.searchsorted(g.lon_edges,loc[:,:,0],side='right')-1
        assert np.array_equal(i,j)
        edges=np.array([-37.99999,-38.,-38.00001])+dy
        assert list(g.coords_to_cell(edges,np.full(3,90.+dx))//g.nlon)==[5,5,4]
# Synthetic equally likely observed origin, independent random orbit, exact propagated endpoint.
g=grid(0,0)
a=rng.integers(0,g.ncells,size=(n,2))
a[:,1]=np.where(a[:,0]==a[:,1],(a[:,1]+1)%g.ncells,a[:,1])
perm=rng.permutation(g.ncells)
p=perm[a];k=kernel(g,np.stack([g.cell_lon[p[:,0]],g.cell_lat[p[:,0]]],axis=1))
obs=k[np.arange(n)[:,None],p]
assert np.all(score(obs)[:,0,0]==1)
assert np.all(score(obs[:,::-1])[:,0,0]==0)
assert np.all(score(obs[:,[0,0]])[:,0,0]==.5)
bad=k[rng.permutation(n)[:,None],p]
hit=score(bad)[:,0,0].mean()
assert abs(hit-.5)<.025
print(n,'injected rotations recovered, reversed rejected, tied half. Shuffled endpoints',round(hit,6))
# Check time propagation against dense, including aliases.
P=rng.uniform(size=(50,50));P/=P.sum(axis=1,keepdims=True)
A=rng.integers(0,50,(n,5))
H={i:rng.uniform(size=(n,50)) for i in (1,3,6,12,17)}
for j,out,d in step(P,A,H,list(H)):
    slow=np.einsum('ijk,ik->ij',np.linalg.matrix_power(P,j)[A],H[j])
    assert np.max(abs(out-slow))<1e-10
print('Dense matrices and independent sparse recursion match at all horizons')
