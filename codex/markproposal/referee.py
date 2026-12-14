"""Independent quadrature and assumption checks. Run after run.py."""
import numpy as np
import json
from scipy.special import logsumexp
from forward import forward, LOW, WIDTH, SIGMA, DATA
from proposal import normalize, ess
from concurrent.futures import ProcessPoolExecutor


def quadrature(level):
    # Separate deterministic cubature. Closed unit-square grid cells in latitude
    # and flight level, tensor Gauss-Hermite nodes in three conditional directions.
    n,m,degree=level
    x=np.full((n*m,5),.5)
    x[:,0],x[:,4]=(np.indices((n,m)).reshape(2,-1)+.5)/np.array([[n],[m]])
    # Central differences, exact solve on BTO arcs 2/4/6, then QR of all data.
    def full(y):
        eps=.0008
        delta=np.eye(5)[1:4]*eps
        a=np.vstack([y]+[y+d for d in delta]+[y-d for d in delta])
        res=(forward(a,.12)[0]-DATA)/SIGMA
        h=res.reshape(7,len(y),12)
        return h[0], ((h[1:4]-h[4:])/(2*eps)).transpose(1,2,0)
    for _ in range(3):
        r,J=full(x)
        x[:,1:4]-=np.linalg.solve(J[:,[0,2,4]],r[:,[0,2,4],None])[...,0]
        x[:,1:4]=np.clip(x[:,1:4],-.2,1.2)
    r,J=full(x)
    Q,R=np.linalg.qr(J)
    x[:,1:4]-=np.linalg.solve(R,Q.transpose(0,2,1)@r[...,None])[...,0]
    z,w=np.polynomial.hermite_e.hermegauss(degree)
    nodes=np.stack(np.meshgrid(z,z,z),axis=-1).reshape(-1,3)
    coef=np.prod(np.meshgrid(w,w,w),axis=0).ravel()
    inv=np.linalg.inv(R)
    samples=np.repeat(x[:,None,:],len(nodes),axis=1)
    samples[:,:,1:4]+=nodes@inv.transpose(0,2,1)
    logq=(np.log(coef)+.5*(nodes**2).sum(1))[None,:]+np.linalg.slogdet(inv)[1][:,None]-np.log(n*m)
    inside=((samples>=0)&(samples<1)).all(2)
    samples=samples[inside]
    chunks=[forward(samples[i:i+4000],.05)[1] for i in range(0,len(samples),4000)]
    def join(k): return np.concatenate([c[k] for c in chunks])
    lw=np.where(join('fuel_ok')&join('mekar_ok'),logq[inside]-.5*join('chi2_total'),-np.inf)
    return dict(level=level,in_box=len(samples),mean_lat=float(normalize(lw)@join('arc7_lat')),
                mean_lon=float(normalize(lw)@join('arc7_lon')),log_kernel_integral=float(logsumexp(lw)))


def stress():
    r=dict(np.load('samples.npz'))
    # Importance-weighted random subset for halving the integration step.
    rng=np.random.default_rng(980165)
    ii=rng.choice(len(r['params']),4096,p=r['weight'])
    check=forward((r['params'][ii]-LOW)/WIDTH,.0125)[1]
    lat=np.abs(check['arc7_lat']-r['arc7_lat'][ii])
    delta=np.abs(check['chi2_total']-r['chi2_total'][ii])
    half=dict(n=len(ii),abs_lat_p99=float(np.quantile(lat,.99)),
              abs_chi2_p99=float(np.quantile(delta,.99)),
              fuel_flips=int((check['fuel_ok']!=r['fuel_ok'][ii]).sum()))
    assert half['abs_lat_p99']<.001 and half['abs_chi2_p99']<.04
    # Additional cruise-prior and shared calibration sensitivity.
    p=r['params']
    w=r['weight']
    bfo=3/SIGMA[6:]
    bias=.5*(r['std_resid'][:,6:]@bfo)**2/(1+bfo@bfo)
    factors={'equal_area_proxy':np.cos(np.deg2rad(p[:,0])),
             'track_N180_sd3':np.exp(-.5*((p[:,2]-180)/3)**2),
             'mach_N084_sd002':np.exp(-.5*((p[:,3]-.84)/.02)**2),
             'shared_BFO_bias_sd3Hz':np.exp(np.minimum(700,bias))}
    scenarios={}
    for k,multiplier in factors.items():
        a=w*multiplier
        a/=a.sum()
        scenarios[k]=dict(mean_lat=float(a@r['arc7_lat']),mean_lon=float(a@r['arc7_lon']),
                          ess=ess(a),max_w=float(a.max()))
    return dict(halved_step=half,sensitivity=scenarios)

if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=2) as pool:
        checks=[pool.submit(quadrature,x) for x in [(25,18,4),(40,28,5)]]
        test=stress()
        test['quadrature']=[c.result() for c in checks]
    print(json.dumps(test,indent=2))
    with open('referee.json','w') as f: json.dump(test,f,indent=2)
