from inputs import *
from itertools import product
masks=masks()
design=list(product(modes,masks))
weights=[0,.1,.25,.5]
mixes=[0,.1,.25]
extra={k:g.normal(B*L) for k,L in modes.items()}
# Each pre-normalization regional numerator is linear in grid A after
# multiplying both mixture components by sum(A L). Store denominator too.
terms=[]
for drift,mask in design:
    L=modes[drift]
    X=masks[mask]
    for f in [1,S,N]:
        terms.append(L*(.75*X*f+.25*(extra[drift]*X*f).sum()))
terms=np.array(terms)
def reducecols(cols):
    # offset i, across bin j, region term t
    v=cols.T@terms.transpose(1,2,0).reshape(430,-1)
    return np.pad(v.reshape(-1,110,len(terms)),((0,0),(0,1),(0,0)))
def ratios(reduced):
    r=reduced.reshape(-1,len(design),3)
    s,n=r[:,:,1]/r[:,:,0],r[:,:,2]/r[:,:,0]
    return np.stack([s,n,n-s],axis=2)
spir=np.einsum('tij,ij->t',terms,spiral)
effects=[];stats=[]; retained=[]
def gridcalc(name,sign,grids,fixed=False):
    out={}
    for drift,mask in design:
        X=masks[mask]
        for frac in weights:
            for mix in mixes:
                across=None
                for model,raw in grids.items():
                    A=(1-frac)*spiral+frac*raw
                    q=g.normal(((1-mix)*g.normal(A*modes[drift])+mix*extra[drift])*X)
                    if across is None: across=q
                    t=g.blocks(q)
                    i,j=np.unravel_index(t.argmax(),t.shape)
                    s,n=q[S].sum(),q[N].sum()
                    effects.append([name,sign,model,frac,mix,drift,mask,s,n,n-s,i,j,t.max(),raw.sum(),A.sum(),
                                    q[:,g.d[:-1]>=50].sum(),.5*abs(q-across).sum()])
                    if frac==mix==.25:
                        out.setdefault(model,[]).append([s,n,n-s])
                        if name=='upstream':
                            assert np.max(abs(q-g.score(g.A,B,like=modes[drift],P=1-X)[1]))<1e-13
    return {k:np.asarray(v) for k,v in out.items()}

R=4096
def describe(name,sign,kind,actual,repl):
    q=np.percentile(repl,[2.5,50,97.5],axis=0)
    for i,(drift,mask) in enumerate(design):
        for j,region in enumerate(['south','north','north_minus_south']):
            stats.append([name,sign,kind,drift,mask,region,actual[i,j],*q[:,i,j],
                          (repl[:,i,j]>0).mean(),(repl[:,i,j]>=actual[i,j]).mean()])
def study(name,p,local=False,siteonly=False):
    # Rows are in consecutive sign pairs for every draw and site.
    ids=np.unique(p['draw'])
    cols=len(p)//len(ids)
    assert np.array_equal(p['draw'].reshape(len(ids),cols),np.tile(ids[:,None],(1,cols)))
    label=p['lat'] if local else None
    J=binids(p['across_nm'])
    W=shifted(np.zeros(len(p)),label)
    Y=shifted(p['along_ne_nm'],label)
    assert np.all(W>=0) and np.all(Y>=0)
    div=len(sites) if local else 1
    if not siteonly:
        rng=np.random.default_rng(18214+len(p))
        counts=rng.multinomial(len(ids),np.ones(len(ids))/len(ids),size=R)/len(ids)
        # Equal matched permutations at each sign. Each location scrambled separately.
        permutations=np.empty((R,len(p)),dtype=np.int32)
        for lat in np.unique(p['lat']):
            slots=np.flatnonzero(p['lat'][::2]==lat)*2
            q=slots[rng.random((R,len(slots))).argsort(1)]
            permutations[:,slots]=q
            permutations[:,slots+1]=q+1
        assert np.array_equal(np.sort(permutations[0]),np.arange(len(p)))
        assert np.all(p['lat'][permutations]==p['lat'])
        assert np.all((permutations%2)==np.arange(len(p))%2)
        red=reducecols(Y)
        unshifted=reducecols(W)[np.arange(len(p)),J]
        joint=red[np.arange(len(p)),J]
        # Each permutation exchanges full offset pairs. Pre-bin every contribution
        # once, reducing regional metrics instead of recomputing 4096 full grids.
        perm=np.zeros((R,2,len(terms)))
        for k in range(0,R,64):
            block=red[permutations[k:k+64],J]
            perm[k:k+64]=block.reshape(len(block),-1,2,len(terms)).mean(axis=1)
    for sign,ix in [('both',np.arange(len(p))),('positive',np.arange(0,len(p),2)),('negative',np.arange(1,len(p),2))]:
        A=scatter(W[:,ix],J[ix])*div/len(ix)
        D=scatter(Y[:,ix],J[ix])*div/len(ix)
        grids={'across':A,'joint':D}
        if not siteonly: grids['shuffle0']=scatter(Y[:,permutations[0,ix]],J[ix])*div/len(ix)
        ref=gridcalc(name,sign,grids)
        if sign=='both':
            print('both-sign',name,len(p),'RAT retained across/joint',round(A.sum(),8),round(D.sum(),8),flush=True)
        if siteonly:continue
        def reduced(v):
            return v[ix].reshape(len(ids),-1,len(terms)).mean(1)*div
        def posterior(m):
            return ratios(.75*spir+.25*m)
        ac,jt=map(reduced,[unshifted,joint])
        sh=(perm.mean(1) if sign=='both' else perm[:,int(sign=='negative')])*div
        for m,v in zip(grids,[ac.mean(0),jt.mean(0),sh[0]]):
            assert np.max(abs(posterior(v)[0]-ref[m]))<1e-11
        delta=ref['joint']-ref['across']
        describe(name,sign,'joint_minus_across',delta,posterior(counts@jt)-posterior(counts@ac))
        describe(name,sign,'joint',ref['joint'],posterior(counts@jt))
        describe(name,sign,'shuffle_minus_across',delta,posterior(sh)-ref['across'])
        describe(name,sign,'joint_minus_shuffle',ref['joint']-posterior(sh).mean(0),ref['joint']-posterior(sh))
        describe(name,sign,'across',ref['across'],posterior(counts@ac))
        # Exploratory second dose after noticing a near tie at 50%.
        high=lambda v:ratios(.5*spir+.5*v)
        describe(name,sign,'joint_rat50',high(jt.mean(0))[0],high(counts@jt))
        # Validate a weighted bootstrap replicate directly against all regional sums.
        draws=counts[0].repeat(len(ix)//len(ids))*len(ids)
        resampled=scatter(Y[:,ix]*draws,J[ix])*div/len(ix)
        for h,(drift,mask) in enumerate(design):
            q=g.score(.75*spiral+.25*resampled,B,like=modes[drift],P=1-masks[mask])[1]
            assert np.max(abs(posterior(counts[0]@jt)[0,h,:2]-[q[S].sum(),q[N].sum()]))<1e-11

gridcalc('upstream','both',{'gaussian':gauss})
p=load('paired')
c=load('crossed')
study('paired',p)
study('crossed',c)
study('local',c,True)
for lat in sites:
    study('site%d'%abs(lat),c[c['lat']==lat],siteonly=True)
write('effects','design sign model rat mix drift mask south north gap i j top rat_retained retained across50 tv_vs_across',effects)
write('uncertainty','design sign comparison drift mask region estimate low median high positive_fraction at_least_estimate_fraction',stats)
write('anchors','label i j lat lon',[['south' if k==0 else 'north',i,j,g.y[i*5+2,j*5+2],g.x[i*5+2,j*5+2]]for k,(i,j)in enumerate(SITES)])
