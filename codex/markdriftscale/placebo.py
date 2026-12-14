import match
from fit import *
import csv
rng=np.random.default_rng(808129)
def placebo():
    match.stress()
    checks={j:[] for j in lags}
    arc=np.array([float(r["km_arc"]) for r in csv.DictReader(open("cohort.csv"))])
    records=list(csv.DictReader(open('traces.csv')))
    g=grid(0,0)
    eligible=u[a]
    summary=[]
    truth=np.zeros((len(lags),2,3));sim=np.zeros((len(lags),2,8192));marg=np.zeros_like(sim)
    for f in range(4):
        path,sel,_=make(f,False,False)
        P=ModelAGDP(path).P_undrog
        I=np.where(sel&eligible)[0]
        starts=g.coords_to_cell(z[I,:,1],z[I,:,0])
        K=np.eye(len(P))[starts].reshape(-1,len(P))
        for h in range(1,18):
            K=K@P
            if h not in lags:continue
            j=lags.index(h)
            ok=out[I,j]>=0
            valid=I[ok]
            X=out[valid,j]
            H=kernel(g,np.stack([x[X],y[X]],1).astype(float))
            vals=K.reshape(len(I),5,-1)[ok]@H.T
            n=len(X)
            L=np.log(1e-6+vals)
            checks[h].append((valid,L[:,0,:]))
            m=L[:,:1,:]-L[:,1:,:]
            w=.5+.5*np.sign(np.where(np.abs(m)<1e-12,0.,m))
            choices=rng.permuted(np.tile(np.arange(n),(8192,1)),axis=1)
            for k,km in enumerate((125,500)):
                W=w[:,2*k:2*k+2].mean(axis=1)
                M=m[:,2*k:2*k+2].mean(axis=1)
                truth[j,k]+=[n,W.trace(),M.trace()]
                rows=[r for r in records if r['variant']=='base' and int(r['km'])==km and int(r['day'])==30*h and int(r['cohort_index']) in valid]
                assert len(rows)==n
                assert W.trace()==sum(.5*(float(r['winNE'])+float(r['winSW'])) for r in rows)
                sim[j,k]+=W[np.arange(n),choices].sum(axis=1)
                marg[j,k]+=M[np.arange(n),choices].sum(axis=1)
    for j,t0 in enumerate(lags):
        for k,km in enumerate((125,500)):
            n,w,m=truth[j,k]
            vals=sim[j,k]/n
            null=marg[j,k]/n
            row=[30*t0,km,int(n),w/n,vals.mean(),*np.quantile(vals,[.025,.975]),np.sum(vals>=w/n),m/n,
                null.mean(),*np.quantile(null,[.025,.975]),np.sum(null>=m/n-1e-12)]
            summary.append(row)
    match.assess(z[:,0],t[a],arc,checks)
    write('placebo','day km n win null_mean null_lo null_hi as_high margin null_margin null_m_lo null_m_hi m_as_high',summary)
if __name__=='__main__':placebo()
