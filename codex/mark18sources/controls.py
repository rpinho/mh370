from charts import *
from operator_test import inverse
rng=np.random.default_rng(100518)
n=4096
v=rng.random((n,3));v[:,0]*=2*np.pi;v[:,1]*=50000
ll=Geod(ellps='WGS84').fwd(np.full(n,92.25),np.full(n,-36.),np.rad2deg(v[:,0]),v[:,1])
x,y=tr.transform(*ll[:2])
assert abs(np.hypot(x,y)*1000-v[:,1]).max()<1e-6
assert abs(np.array(tr.transform(x,y,direction='INVERSE'))-ll[:2]).max()<1e-10
print('WGS84 round-trips',n)
u=np.arange(n,dtype=float)*7
left=sh.box(u,-2,u+5,2)
gap=sh.box(u+1,-1,u+4,1)
ring=left-gap
assert np.allclose(sh.area(ring),14)and not sh.contains_xy(ring,u+3,0).any()
assert sh.contains_xy(ring,u+.5,0).all()
assert not sh.contains_xy(ring,np.roll(u,1)+.5,0).any()
print('geometric subtractions and wrong row nulls',n)
a=np.zeros((n*7,7,3),int)+[80,100,156];b=a.reshape(n,7,7,3)
b[:,2:5,2:5]=[170,208,195]+rng.integers(-8,9,(n,3,3,3))
assert mask(a,15).reshape(n,7,7)[:,3,3].all()
b[:,:,:]=[80,100,156];b[:,3,3]=[170,208,195]
assert not mask(a,50).any()
print('color controls injection and isolated speck',n)
for name,loc in marks.items():
    p=utm(*geo[[v is not None for v in loc]].T)
    controls=np.array([v for v in loc if v is not None])
    Q=p-p.mean(0)
    m=rng.uniform(.7,1.5,(n,1,2))*[1,-1]
    def legal(z):
        v=z.mean(1,keepdims=True)
        fac=(Q*(z-v)).sum(1)/(Q**2).sum(0)
        residual=z-v-Q*fac[:,None,:]
        return (np.linalg.norm(residual,axis=-1).max(1)<3)&(fac[:,0]>0)&(fac[:,1]<0)
    assert legal(Q*m+300+rng.uniform(-.5,.5,(n,len(Q),2))).all()
    idx=np.argsort(rng.random((2*n,len(p))),axis=1)
    idx=idx[(idx!=np.arange(len(p))).any(1)][:n]
    assert len(idx)==n and not legal(controls[idx]).any()
print('registration perturbations and mismatched nulls',len(marks)*n)
for mode in ('ETO','GMT'):
    pixels=rng.uniform([215.,460.],[310.,590.],(n,2))
    x,y=((pixels-[350,400])/200).T
    L=np.array(json.load(open(W/'markoperator/src/fit.json'))[f"[2019, '{mode}']"])
    target=(np.c_[np.ones(n),x,y,x*x,x*y,y*y]@L)/[60,-60]+[78,-20]
    assert abs(inverse(L,target)-pixels).max()<1e-4
print('operator round trips',n*2)
for r in csv.DictReader(open('charts.csv')):
    if r['threshold']=='30'and r['fit']=='axes'and r['map']!='1-28':
        assert [r[k]for k in ('A','SE','early','late','south')]==list('01111')
        assert r['north']==('0'if r['map']in ('2-5','5-33')else '1')
print('6 primary panels x 6 real label checks')
