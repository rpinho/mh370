import numpy as np
import csv,sys
import model as m
from scan import n0,chart,write
from scipy.optimize import brentq
sys.path.insert(0,'../../markradio15/src')
import fields as alt

def limits(p):
    # Build signed each-side conditions from individual predictions without abs, >0 good.
    tau=(p[...,None,:2]-m.center)/m.scale
    combo=(tau/m.scale).sum(axis=-1)/np.sqrt(np.sum(1/m.scale**2,axis=1))
    a=tau.reshape((*p.shape[:-2],8));b=combo.reshape((*p.shape[:-2],4))
    signed=np.concatenate([a,b],axis=-1)
    freq=p[...,2:].reshape((*p.shape[:-2],4))
    first=np.concatenate([signed+1,(freq-np.tile([164,-20],2))/23],axis=-1)
    last=np.concatenate([1-signed,(np.tile([210,26],2)-freq)/23],axis=-1)
    return first,last

def bracket(s):
    c=n0(s)
    lo=np.full((*np.shape(s),2),-15.)
    hi=-lo
    for _ in range(41):
        mid=(lo+hi)/2
        p=m.predict(*chart(np.broadcast_to(np.asarray(s)[...,None],mid.shape),np.asarray(c)[...,None]+mid))
        lower,upper=limits(p)
        flag=np.stack([np.min(lower[...,0,:],axis=-1)<0,np.min(upper[...,1,:],axis=-1)>=0],axis=-1)
        lo=np.where(flag,mid,lo);hi=np.where(flag,hi,mid)
    return (lo+hi)/2

def numerical():
    S=np.arange(-800,801)*.25
    off=n0(S)
    N=np.arange(-600,601)*.025
    lowest=np.full(16,np.inf)
    for i in range(0,len(S),32):
        z=off[i:i+32]
        p=m.predict(*chart(S[i:i+32,None],z[:,None]+N))
        lo,hi=limits(p)
        change=np.diff(lo,axis=1)
        lowest=np.minimum(lowest,change.min(axis=(0,1)))
        assert (change>0).all() and (np.diff(hi,axis=1)<0).all()
        t,f=m.slack(p)
        assert np.array_equal((lo.min(-1)>=0)&(hi.min(-1)>=0),(t>=0)&(f>=0))
    print('Minimum normalized movement per normal step',lowest)
    b=bracket(S)
    ok=b[:,0]<=b[:,1]
    sampled=np.array([int(r['joint'])>0 for r in csv.DictReader(open('sweep.csv'))])
    assert np.all(ok|~sampled)
    # Regression for the thin feasible strip missed by the 25 m normal mesh.
    missed=(S==-41.)
    assert bool(ok[missed][0]) and not bool(sampled[missed][0])
    left,right=b[missed][0]
    assert 0<right-left<.025
    check=m.predict(*chart(-41.,float(n0(-41.))+(left+right)/2))
    assert min(m.slack(check))>0
    print('Bisection grid s',S[ok][[0,-1]],'missed rows',S[ok&~sampled])
    roots=np.flatnonzero(ok[:-1]!=ok[1:])
    assert len(roots)==2
    def width(s):
        a,b=bracket(s)
        return b-a
    out=[]
    for i in roots:
        r=brentq(width,S[i],S[i+1],xtol=1e-8)
        for s in [r-.1,r,r+.1]:
            a,b=bracket(s)
            c=n0(s)
            x,y=chart(s,c+(a+b)/2)
            p=m.predict(x,y)
            u,v=limits(p)
            t,f=m.slack(p)
            print('s',s,'normal interval',a,b,'active inequalities',np.argmin(u),np.argmin(v),'slacks',t,f)
            if abs(s-r)>.01:assert (min(t,f)>0)==(abs(s)<abs(r))
            out.append([s,c,a,b,float(x),float(y),t,f])
    write('edges','s n0 minimum_n maximum_n lon_mid lat_mid timing_mid hz_mid',out)
    # Entire geographic domain versus physical timing prior is outside scope.

def independent():
    q=np.column_stack([m.D,m.H]);v=np.column_stack([m.U,m.W])
    probe=np.array([-.10,-.05,-.025,0.,.025,.05,.1,.25,.5,1.])
    stats=np.zeros((3,len(probe)),dtype=np.int64)
    a=np.load('../../markwide/src/dhj0valid_enclosed.npz')['witness']
    spans=a[a[:,0]==1005,1:].astype(int)
    counts=np.zeros(3,dtype=np.int64)
    nearest=np.ones(2)
    # Expand spans independently in row order, using direct per-row index arithmetic.
    for batch in np.array_split(spans,40):
        X=np.concatenate([84.98+.000275*(np.arange(i,j)+.5) for r,i,j in batch])
        Y=np.repeat(-32.61-.000225*(batch[:,0]+.5),batch[:,2]-batch[:,1])
        n=len(X)
        timing=[];hz=[]
        for ep in ('hermite','linear'):
            B,F=alt.exact(X,Y,np.tile(q,(n,1,1)),np.tile(v,(n,1,1)),ep)
            timing.append(1-np.max(abs(alt.margins(B)),axis=(1,2)))
            err=m.observed-m.warm-F
            hz.append(23-np.max(abs(err+5),axis=1))
        timing.append(np.minimum(*timing))
        hz.append(np.minimum(*hz))
        nearest=np.minimum(nearest,[np.min(abs(timing[-1])),np.min(abs(hz[-1]))])
        for i,(t,f) in enumerate(zip(timing,hz)):
            stats[i]+=np.sum((t[:,None]>=0)&(f[:,None]+probe>=0),axis=0)
            counts[i]+=np.sum(t>=0)
    print('Nearest timing and frequency margins to zero',nearest)
    assert min(nearest)>1e-8
    print('Single model, joint timing counts',counts)
    print('Sweep expansions Hz',probe,'\n',stats)
    rows=[]
    for i,ep in enumerate(['hermite','linear','both']):
        for j,val in enumerate(probe):
            rows.append([ep,val,counts[i],stats[i,j]])
    write('sensitivity','ephemeris gate_expansion_hz timing joint',rows)
    record=list(csv.DictReader(open('witness.csv')))[-1]
    assert counts[-1]==int(record['timing'])
    assert stats[-1,3]==int(record['joint'])
    assert stats[-1,-1]==int(record['wide1'])
if __name__=='__main__':
    numerical()
    independent()
