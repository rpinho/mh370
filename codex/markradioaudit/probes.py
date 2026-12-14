from resolve import *
from itertools import product

def random(endpoints=False):
    rng=np.random.default_rng(8126)
    n=4096; total=0; maxerror=0.; minmargin=1e3
    for k in range(1,11):
        for m in methods:
            H=hulls(k,m,60,10120)
            T,Q,V,*_=H
            a,b=curve(k,m)[:2]
            idx=rng.integers(0,len(T),n)
            idx[:len(T)]=np.arange(len(T))
            s=rng.uniform(0,1,n)
            s[:len(T)]=0
            idx[-len(T):]=np.arange(len(T))
            s[-len(T):]=1
            basis=np.c_[(1-s)**3,3*s*(1-s)**2,3*s*s*(1-s),s**3]
            t=T[idx,0]*(1-s)+T[idx,1]*s
            site=pts[671]
            x,y,_=g.fwd(*np.broadcast_arrays(*site,rng.uniform(0,360,n),np.full(n,10120)))
            theta=rng.uniform(0,360,n);sign=rng.choice([-1,1],n)
            w=int(m[1]) if m[0]=='s' else np.inf
            stored=[]
            for i in range(2):
                tv=t+delay*i
                q,v=a(tv),b(tv)
                assert np.max(abs(q-np.einsum('ij,ijk->ik',basis,Q[idx,i])))<1e-6
                assert np.max(abs(v-np.einsum('ij,ijk->ik',basis,V[idx,i])))<1e-6
                q[:,:2]*=rng.choice([.99,1.01],(n,1))
                q+=rng.choice([-1,1],(n,3))*[8,8,1]
                v+=rng.choice([-1,1],(n,3))*[4,4,.3048]/w
                q=vec(theta,sign,q)
                v=vec(theta+rng.choice([-.5,.5],n),sign,v)
                xx,yy,_=g.fwd(x,y,np.rad2deg(np.arctan2(q[:,0],q[:,1])),size(q[:,:2]))
                stored.append(((xx,yy,q[:,2]),q,v))
            for ep in ephem:
                vals=[]
                for i,(p,q,v) in enumerate(stored):
                    z,r=exact(ep,i,p,q,v)
                    l,o=direct(ep,i,(x,y),q,v)
                    maxerror=max(maxerror,np.max(abs(r-o)),np.max(abs(z-l)))
                    vals.append(r)
                minmargin=min(minmargin,np.min(diff(ep,k,m,1,H,site)[idx]-(vals[0]-vals[1])))
                total+=n
    print('both orbits, phase endpoints and perturbed corners',total,'Cartesian max error',round(maxerror,10),'cell margin Hz',round(minmargin,6))
    assert maxerror<1e-6 and minmargin>0

def tight():
    rng=np.random.default_rng(663)
    n=4096; total=0;swaps=0
    for ep in ephem:
        for h in [0,10,-1]:
            for id in [671,1606]:
                free=h==-1
                extra=np.zeros(2) if free else contact(h)[1]
                tail=10120 if free else 120
                center=g.fwd(*pts[id],300.,9000.)[:2] if free else pts[id]
                r=1420 if free else 120
                H=hulls(4,'s1',60,tail,extra)
                result=localcheck(ep,id,r,'s1',H,1,.5,center,True)
                if len(result)!=6:continue
                candidate,top,L,U,P,F=result
                T=H[0][candidate]
                ti=rng.integers(0,len(T),n)
                ai=rng.integers(0,1440,n)
                sign=np.where(ai<720,1,-1)
                angle=ai*.5+rng.choice([-.25,.25],n)
                t=T[ti,rng.integers(0,2,n)]
                x,y,_=g.fwd(*np.broadcast_arrays(*center,rng.uniform(0,360,n),np.full(n,r,dtype=float)))
                a,b=curve(4,'s1')[:2]
                z=[]
                for i in range(2):
                    q=a(t+i*delay)
                    q[:,:2]-=extra
                    q[:,:2]*=rng.choice([1.01,.99],(n,1))
                    q+=rng.choice([-1,1],(n,3))*[8,8,1]
                    v=b(t+i*delay)+rng.choice([-1,1],(n,3))*[4,4,.3048]
                    v[:,2]=b(t+i*delay)[:,2]+(1-2*i)*.3048
                    l,o=direct(ep,i,(x,y),vec(angle,sign,q),vec(angle+rng.choice([-.5,.5],n),sign,v))
                    assert np.all((L[i][ti,ai]<=l)&(l<=U[i][ti,ai])&(P[i][ti,ai]<=o)&(o<=F[i][ti,ai]))
                    z.append(o)
                assert np.all(z[0]-z[1]<=top[ti,ai]+1e-7)
                swaps+=int(np.sum(z[0]<P[1][ti,ai]))
                swaps+=int(np.sum(z[0]>F[1][ti,ai]))
                total+=n
    print('tight sector corners enclosed',total,'wrong-order rejections',swaps)
    assert total>=4096 and swaps>.98*total

def frequency():
    rng=np.random.default_rng(10002)
    n=8192
    common=rng.uniform(17,130,n)
    first=rng.uniform(0,6,n)
    errs=rng.uniform(-28,18,(n,2))
    p=182-common-first-errs[:,0]
    q=-2-common-errs[:,1]
    def allowed(x,y):
        return (np.maximum(17,np.maximum(158-x,-20-y))<=np.minimum(130,np.minimum(210-x,26-y)))
    assert np.all(allowed(p,q)) and not allowed(q,p).any()
    print('hot injected',n,'all pass, reversed all fail, shuffled fails',(~allowed(p,rng.permutation(q))).sum())
    assert (p-q).min()>=132 and (p-q).max()<=230
    assert allowed(164-50-6,26-50) and not allowed(164-50-6.00001,26-50)
if __name__=='__main__':frequency();random();tight()
