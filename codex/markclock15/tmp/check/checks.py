from bounds import *
from phases import necessary,envelope,paths,velocities
from pyproj import Transformer,Geod
def dot(a,b):return (a*b).sum(-1)
def unit(a):return a/norm(a,axis=-1,keepdims=True)
def simulate():
    rng=np.random.default_rng(7059)
    ecef=Transformer.from_crs(4979,4978,always_xy=True)
    geod=Geod(ellps='WGS84')
    total=0
    g=cone()
    for pair in states():
        n=14000
        s,v=pair[0]
        e=unit(np.cross(s,[0.,0.,1.]))
        f=np.cross(e,unit(s))
        phi=rng.uniform(-np.pi,np.pi,(n,1))
        R=6375000.
        d=(495679+18400+rng.uniform(-485.,485.,(n,1)))*C*.5e-6-norm(s-G)
        cosine=(norm(s)**2+R**2-d**2)/(2*norm(s)*R)
        p=unit(s)*cosine+np.sqrt(1-cosine**2)*(np.cos(phi)*e+np.sin(phi)*f)
        x=np.degrees(np.arctan2(p[:,1],p[:,0]))
        y=np.degrees(np.arcsin(p[:,2]))
        h=rng.uniform(1200.,14400.,n)
        lon,lat,_=geod.fwd(x,y,rng.uniform(-180,180,n),rng.uniform(1,3000,n))
        hz=rng.uniform(-1100,1100,n)
        values=[]
        for (s,v),X,Y,H in [(pair[0],x,y,h),(pair[1],lon,lat,h+hz)]:
            a=np.stack(ecef.transform(X,Y,H),1)
            b=np.stack(ecef.transform(X,Y,H*0),1)
            r=unit(s-a);q=unit(I-b)
            east=np.stack((-np.sin(np.radians(X)),np.cos(np.radians(X)),H*0),1)
            up=unit(a-b);north=np.cross(up,east)
            eta=dot(up,r)
            delta=np.stack((dot(r-q,east),dot(r-q,north)),1)
            bias=112-U*dot(v,r)-D*dot(v,unit(s-G))
            clock=(norm(s-a,axis=1)+norm(s-G))*2.e6/C-495679
            values.append((eta,delta,bias,clock))
        sel=abs(values[0][3]-18400)<=570
        assert sel.sum()>=9000
        for eta,delta,bias,clock in values:
            assert np.all((eta[sel]>=g['eta_min'])&(eta[sel]<=g['eta_max']))
            assert norm(delta[sel],axis=1).max()<=g['delta']
            assert bias[sel].min()>g['bias_min'] and bias[sel].max()<g['bias_max']
        for j,k in enumerate(('d_eta','d_delta','d_bias')):
            m=values[0][j]-values[1][j]
            assert (norm(m[sel],axis=1) if j==1 else abs(m[sel])).max()<=g[k]
        warm=rng.random(n)<.5
        common=warm*rng.uniform(17.,130.,n)
        generated=[]
        for k,(eta,delta,bias,_) in enumerate(values):
            target=[182.,-2.][k]
            H=rng.uniform(-200.,200.,(n,2))
            add=warm*rng.uniform(0,6,n) if k==0 else 0.
            error=rng.uniform(-28.,18.,n)
            z=(target-common-add-error-bias-U*dot(delta,H))/(U*eta)
            generated.append(np.c_[H,z][sel])
        A,B=generated
        result=necessary([(w,w) for w in (A,B,A-B)],g)
        assert np.all(result[warm[sel].astype(int),np.arange(len(A))])
        negative=B.copy();negative[:,2]=5
        assert not necessary([(w,w) for w in (A,negative,A-negative)],g).any()
        perm=rng.permutation(len(B))
        mixed=B[perm].copy()
        mixed[:,2]=A[:,2]
        assert not necessary([(w,w) for w in (A,mixed,A-mixed)],g).any()
        total+=len(A)
    count=0
    for case,ref,path in paths():
        for method in ('w1','w2','w4','w8','pchip','cubic'):
            T,B=envelope(path,method)
            k,fn=velocities(path,method)
            i=rng.integers(0,len(T),512)
            z=T[i,0]+rng.random(len(i))*(T[i,-1]-T[i,0])
            for (lo,hi),actual in zip(B,(fn(z),fn(z+GAP),fn(z)-fn(z+GAP))):
                assert np.all((lo[i]<=actual)&(hi[i]>=actual))
            count+=len(i)
    print('injected pairs and each negative class',total,'velocity triples',count)
if __name__=='__main__':simulate()
