from model import *
from witnesses import stress,bump
from itertools import product

def rate(a,t):
    # Uniform row spacing and strictly negative neighboring secants at both bursts.
    d,e,f=np.diff(a,axis=1).T
    assert np.max([d,e,f])<0.
    return (6*t*(1-t)*e+(3*t*t-4*t+1)*(2*d*e/(d+e))+
            (3*t*t-2*t)*(2*e*f/(e+f)))
rng=np.random.default_rng(15891)
rows=[]
for j,x in enumerate([303.5,311.527]):
    n=int(x)
    v=base[n-1:n+3,2]
    offset=np.array(list(product([-.49,.49],repeat=4)))
    control=np.r_[offset,rng.uniform(-.5,.5,(8192,4))]
    h=v[None,:]+control*.3048
    assert np.array_equal(np.rint(h/.3048),np.rint(np.broadcast_to(v,h.shape)/.3048))
    independent=rate(h,x-n)
    f=PchipInterpolator(np.arange(n-1,n+3),h,axis=1)
    assert np.max(abs(f(x,1)-independent))<1e-9
    chosen=(np.argmin if j else np.argmax)(independent[:16])
    shifted=stress(base,.49)[n-1:n+3,2]
    assert np.max(abs(h[chosen]-shifted))<1e-9
    for i in range(16):
        rows.append(dict(time=x,signs=''.join('+' if z>0 else '-' for z in offset[i]),
                         speed=independent[i],selected=int(i==chosen)))
save('corners.csv',rows)
t=rng.uniform(300,315,8192)
delta=1.e-6
a,v=bump(t,.6)
assert abs((bump(t+delta,.6)[0]-bump(t-delta,.6)[0])/(2*delta)-v).max()<1.e-7
print('PCHIP height stencils at 2 epochs, each 16 corners and 8192 interior controls verified')
print('Smooth perturbation 8192 derivative checks passed')
with open('witnesses.csv') as f:
    cases=list(csv.DictReader(f))
for r in cases:
    if r['method']=='pchip':
        assert (float(r['round_drop'])>=132)==(r['site']!='1357')
    if r['method']=='cubic':
        assert float(r['smooth_drop'])>132
