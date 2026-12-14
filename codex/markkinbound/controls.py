from kernel import *
import numpy as np,sys
from scipy.interpolate import PchipInterpolator
sys.path.insert(0,'../../markradio15/src')
import fields as F
n=4096
rng=np.random.default_rng(715607)
site=(92.4070625,-35.8235625)
t=np.array(list(map(float,T)))
def injections():
    bias=rng.uniform(17,130,(n,1))
    err=rng.uniform(-28,18,(n,2))
    y=[182,-2]-err-bias-rng.uniform(0,6,(n,1))*[1,0]
    assert np.all(F.freq(y,y)<=0)
    def req(x):return (x[:,0]-x[:,1])>=132
    assert req(y).all() and not req(y[:,::-1]).any()
    altered=y.copy()
    altered[:,1]=rng.permutation(altered[:,1])
    assert not req(np.array([[132-1e-9,0.]])).any()
    assert req(np.array([[132.,0.]])).all()
    print(n,'shared-offset injections accepted, reversals rejected; scrambled pairs passing one-sided contrast',int(req(altered).sum()))
def direct():
    with ZipFile('../../markradio15/src/boeing.zip') as z:
        data=np.loadtxt(z.open('Case 04.csv'),delimiter=',',skiprows=1)
    x=data[:,1:]*[1852,1852,.3048]
    p=PchipInterpolator(data[:,0],x)
    end=np.loadtxt('../../markaltcontinue/src/trajectory.csv',delimiter=',',skiprows=1)[-1,1:3]
    q=F.rotate(p(t)-np.r_[end+x[-1,:2],0],145)
    v=F.rotate(p(t,1),145)
    out=json.loads(Path('radio.json').read_text())
    for rec in out:
        k=[303,311].index(rec['epoch'])
        def z(b):return float(Q(rec[b]))
        def draw(a):
            u,w=z(a+'L'),z(a+'U')
            return np.r_[u,w,rng.uniform(u,w,n-2)]
        h=draw('h');vz=draw('v')
        def batch(y,a):
            A=np.tile(y,(n,1,1)); A[:,k,2]=a;return A
        def pred(w):
            return F.exact(*site,batch(q,h),batch(v,w),rec['ep'])[1,:,k]
        b=pred(0.);c=pred(1.)-b
        assert np.max(abs(pred(vz)-(b+c*vz)))<2e-10
        assert b.min()>=z('bL') and b.max()<=z('bU')
        assert c.min()>=z('cL') and c.max()<=z('cU')
    print(n*len(out),'direct evaluations of B,c in bounds via pyproj and independent radio link')
    for file in ['../../marksplice/src/exact.csv','../../markaltjoint/src/broad_0_6.csv','../../markaltjoint/src/broad_0.499_6.csv']:
        rows=list(csv.reader(open(file)))[1:]
        table={Q(a[0]):list(map(Q,a[1:])) for a in rows}
        a=q.copy();d=v.copy()
        for i,j in enumerate(T): a[i,2],d[i,2]=map(float,table[j][:2])
        ep=['hermite','linear']
        y=np.array([F.exact(*site,a[None],d[None],e)[1,0] for e in ep])
        # Common first-only 6 Hz drop, both ephemerides.
        lo=max(17.,float(np.max([164,-20]-y-[6,0])))
        hi=min(130.,float(np.min([210,26]-y-[6,0])))
        assert lo<=hi
        print(file,'minimum pair contrast',round(y[:,0].min()-y[:,1].max(),7),'shift for drop 6',round(lo,7),round(hi,7))
        for i,e1 in enumerate(ep):
            for j,e2 in enumerate(ep):
                D,C=frequencies(6,e1,e2)
                assert sum(c*table[k][1] for c,k in zip(C,T))>=D
                assert y[i,0]-y[j,1]<=132+float(sum(c*table[k][1] for c,k in zip(C,T))-D)
def dual():
    records=json.loads(Path('duals.json').read_text())
    main=next(r for r in records if r['mesh']==256 and r['halfwidth']=='0')
    D,C=frequencies(6,main['ep1'],main['ep2'])
    L={int(k):Q(z) for k,z in main['heights'].items()}
    M={Q(k):Q(z) for k,z in main['accels'].items()}
    # Verify integrated identities using trajectories propagated independently.
    for m in [0,256]:
        atoms,S=distribute(M,m)
        a,v,h=rng.uniform(-1.,1.,(3,n))
        target=np.zeros(n);pred=np.zeros(n);wrong=np.zeros(n)
        density=Q(0)
        def node(x):
            z=np.zeros(n)
            if x in T:z+=float(C[T.index(x)])*v
            if x in L:z-=float(L[x])*h
            if x in atoms:z-=float(atoms[x])*a
            return z
        for x,y,l,b,r in cells(C,L,M,m):
            target+=node(x)
            density+=S.get(x,0)
            d=float(y-x);j=rng.uniform(-1.,1.,n)
            a1=a+d*j
            target-=float(density)*d*(a+a1)/2
            pred+=float((l+b+r)*(y-x)/3)*j
            wrong+=float((l+b+r)*(y-x)/3)*np.roll(j,1)
            h+=d*(v+d*(a/2+d*j/6))
            v+=d*(a+d*j/2)
            a=a1
        target+=node(y)
        err=np.max(abs(target-pred))
        assert err<1e-9 and np.all(abs(target-wrong)>1.e-9)
        assert abs(target).max()<=float(kernel(C,L,M,m))
        print(n,'injected continuous trajectories, smoothing mesh',m,'worst identity error',format(err,'.3g'),'permuted trajectories rejected')
    from copy import deepcopy
    for mode in ['heights','accels']:
        bad=deepcopy(main);bad[mode][next(iter(bad[mode]))]='100'
        try:check(bad,heights())
        except AssertionError:pass
        else:raise AssertionError('tampering missed')
    print('two corrupt duals rejected')
injections()
direct()
dual()
