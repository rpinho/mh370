from concurrent.futures import ProcessPoolExecutor
import numpy as np
import json


def accepted(delay,miss):
    return (np.abs(delay)<.01)&(np.abs(miss)<2)


def simulate(seed):
    g=np.random.default_rng(seed)
    n=1024
    def draw():
        h=g.uniform(6000,11000,n)
        w=g.uniform(14,22,n)
        v=g.uniform(140,210,n)
        a=g.uniform(0,2*np.pi,n)
        rate=g.uniform(.0001,.008,n)
        return h,w,v,a,rate
    def exact(params):
        h,w,v,a,r=params
        t=h/w
        return np.column_stack([t,v*(np.cos(a)-np.cos(a+t*r))/r,v*(np.sin(a+t*r)-np.sin(a))/r])
    q=draw()
    y=exact(q)
    h,w,v,a,r=q
    # Independent midpoint quadrature and linearly interpolated zero crossing.
    m=1024
    hstep=h-w*np.floor(h/w)
    t=np.floor(h/w)+hstep/w
    theta=a[:,None]+(r*t)[:,None]*(np.arange(m)+.5)/m
    pred=np.column_stack([t,v*t*np.sin(theta).mean(axis=1),v*t*np.cos(theta).mean(axis=1)])
    counts=[]
    for targets in (y,exact(draw()),g.permutation(y)):
        dt,e,north=(pred-targets).T
        counts.append(int(accepted(dt,np.hypot(e,north)).sum()))
    return dict(seed=seed,injected=counts[0],random=counts[1],scramble=counts[2],
                passed=counts[0]>=1014 and max(counts[1:])<=10)


if __name__=='__main__':
    with ProcessPoolExecutor(3) as p:
        checks=list(p.map(simulate,[293,941,1927]))
    print(checks)
    if not all(r['passed'] for r in checks):
        raise ValueError('control failure')
    with open('controls.json','w') as f:
        json.dump(checks,f,indent=2)
