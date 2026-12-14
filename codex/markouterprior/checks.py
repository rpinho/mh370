from core import *
rng=np.random.default_rng(98377)
n=4096
x=rng.uniform(86,95,n)
y=rng.uniform(-39,-33,n)
ang=rng.uniform(0,360,n)
for lo,hi in [(0.,119.99),(120.01,700)]:
    d=rng.uniform(lo,hi,n)
    a,b,_=geo.fwd(x,y,ang,d)
    recovered=geo.inv(x,y,a,b)[2]
    assert np.max(abs(d-recovered))<1e-5
    print('distance controls',lo,hi,'inside 120 m',int((recovered<=120).sum()))
perm=np.roll(np.arange(n),37)
print('scrambled pairs within threshold',int((geo.inv(x,y,x[perm],y[perm])[2]<=120).sum()))
assert min(geo.inv(x,y,x[perm],y[perm])[2])>120
# Synthetic island, boundary and clipped-fragment tests
u=np.arange(n)*5.
base=s.difference(s.box(u,0,u+4,4),s.box(u+1,1,u+3,3))
assert not intersecting(base,s.box(u+1,1,u+3,3))
assert sorted(intersecting(base,s.box(u+.7,2,u+1.1,3)))==[(i,i)for i in range(n)]
assert not intersecting(base,s.box(u+4,0,u+5,4))
print(n,'each overlap positives, island negatives, touching negatives')
for _ in range(n):
    a=np.zeros((31,31),bool)
    a[1:-1,1:-1]=True
    j=rng.integers(3,28)
    a[:,j]=False
    z,edge=local_label(a,5,1)
    assert not z[5,-2]and not edge
    a[rng.integers(1,30),j]=True
    z,edge=local_label(a,5,1)
    assert z[5,-2]and not edge
    a[0,1]=True
    assert local_label(a,5,1)[1]
print(n,'barriers and reconnects and truncations')
