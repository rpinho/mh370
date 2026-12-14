"""Procedural checks, including calibrated synthetic tests before real-data IS."""
import numpy as np
from scipy.stats import multivariate_t
from forward import forward, LOW, WIDTH, engine, SIGMA
from proposal import fit, proposal, A, B, normalize
import json

def controls():
    rng=np.random.default_rng(77105)
    n=2048
    # Analytic injected target with independent uniform A, Normal B in cube.
    mu,sd=np.array([.31,.56,.67]),np.array([.045,.04,.055])
    def target(x): return (x[:,B]-mu)/sd
    p=proposal(target,8,5,steps=2)
    x=p.sample(rng,n*256)
    inside=((x>=0)&(x<1)).all(1)
    q=p.logq(x)
    logw=np.where(inside,-.5*(target(x)**2).sum(1)-q,-np.inf)
    rw=np.exp(logw).reshape(n,-1)
    expected=(2*np.pi)**1.5*sd.prod()
    ratio=float(rw.mean()/expected)
    assert abs(ratio-1)<.004
    means=(rw[:,:,None]*x.reshape(n,-1,5)).sum(1)/rw.sum(1)[:,None]
    assert np.max(abs(means.mean(0)[B]-mu)/sd)<.01
    assert np.max(abs(means.mean(0)[A]-.5))<.005
    # Independent pointwise density incl. contribution of uniform prior.
    ref=multivariate_t.pdf(x[:n,B],loc=p.x[0,B],shape=p.L[0]@p.L[0].T,df=p.df)
    np.testing.assert_allclose(.99*ref+.01*inside[:n],np.exp(q[:n]),rtol=1e-10)
    # No clipping, include the uniform mixture only on the cube.
    edge=np.array([[.1,1.1,.54,.67,.4],[.5,-.02,.6,.2,.5]])
    edge_ref=multivariate_t.pdf(edge[:,B],loc=p.x[0,B],shape=p.L[0]@p.L[0].T,df=p.df)
    np.testing.assert_allclose(.99*edge_ref,np.exp(p.logq(edge)),rtol=1e-10)
    # Synthetic RK4 observations. Fit the 3 conditional parameters with A fixed.
    truth=.08+.84*rng.random((n,5))
    y,r=forward(truth,.10)
    full=np.c_[LOW+WIDTH*truth,rng.uniform(180,260,n),rng.uniform(15,19,n),rng.uniform(-90,90,n)]
    other=engine.evaluate_batch("class2b_rec_glide", full, dt_hr=.10)
    for k in ["chi2_total","arc7_lat","arc7_lon","fuel_ok","mekar_ok"]:
        np.testing.assert_array_equal(r[k],other[k])
    synthetic=y+SIGMA*rng.normal(size=y.shape)
    def resid(z):
        data=forward(z,.10)[0]
        return (data-np.tile(synthetic,(len(z)//n,1)))/SIGMA
    init=truth.copy()
    init[:,B]=.5
    est=fit(init,resid,steps=4)
    good=((resid(est)**2).sum(1)<30).mean()
    assert good>.965
    # Deranged channels and independent prior pairs scored at fixed truths.
    scramble=synthetic[:,[4,2,5,0,1,3,9,11,7,10,6,8]]
    scrambled=(((y-scramble)/SIGMA)**2).sum(1)
    unmatched=(((y-np.roll(synthetic,1,axis=0))/SIGMA)**2).sum(1)
    def sham(z):
        return (forward(z,.10)[0]-np.tile(scramble,(len(z)//n,1)))/SIGMA
    refit=fit(init,sham,steps=4)
    refit_accept=int(((sham(refit)**2).sum(1)<30).sum())
    assert refit_accept==0
    assert (scrambled<30).sum()==0
    assert (unmatched<30).mean()<.005
    try: normalize(np.array([-np.inf]))
    except ValueError: pass
    else: raise AssertionError()
    return dict(n=n, analytic_evidence_ratio=ratio,
                analytic_means=means.mean(0).tolist(), conditional_recovery=float(good),
                scramble_accept=int((scrambled<30).sum()), random_pair_accept=int((unmatched<30).sum()),
                scramble_refit_accept=refit_accept, exact_prefix_match=n)
if __name__=='__main__':
    print(json.dumps(controls(),indent=2))
