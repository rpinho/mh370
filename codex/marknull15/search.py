import numpy as np
from itertools import product
from multiprocessing import Pool
from model import *

# Fit a trigonometric polynomial on equally spaced common yaw angles.
def maximize_yaw(d):
    n=d.shape[-1]
    peak=np.argmax(d,axis=-1)
    ang=peak*(2*PI/n)
    coef=np.fft.rfft(d,axis=-1)[...,1:]*2/n
    coef[...,-1]*=.5
    k=np.arange(1,n//2+1,dtype=float)
    for _ in range(5):
        v=coef*np.exp(1j*k*ang[...,None])
        slope=(-k*v.imag).sum(axis=-1)
        curv=(-k*k*v.real).sum(axis=-1)
        ang=ang-np.clip(slope/np.minimum(-1e-13,curv),-PI/n,PI/n)
    score=d.mean(axis=-1)+(coef*np.exp(1j*k*ang[...,None])).real.sum(axis=-1)
    return score,ang

def grid(method,n=4):
    a,b=reference-60,reference+60
    k=np.arange(np.floor(a)-1,np.ceil(b)+DT+1,.5 if method.startswith('s') else 1.)
    knots=np.unique(np.r_[a,b,303.5,k[(k>a)&(k<b)],(k-DT)[(k-DT>a)&(k-DT<b)]])
    return np.r_[(knots[:-1,None]+(knots[1:]-knots[:-1])[:,None]*np.arange(n)/n).ravel(),b]

def measure(t,theta,method,geo,site,sign,orbits=ORBITS):
    pts=[place(path(method,geo,t+j*DT),geo,site,theta,sign) for j in [0,1]]
    values=[]
    for orb in orbits:
        terms=[radio(pts[j],state(j,orb)) for j in [0,1]]
        diff=np.stack([terms[0][k]-terms[1][k] for k in range(3)],axis=-1)
        values.append((diff,terms[0][-1],terms[1][-1]))
    return values

def sweep(t,method,geo,site,sign,n=16):
    yaw=2*PI*np.arange(n)/n
    vals=measure(t[:,None],yaw,method,geo,site,sign)
    return maximize_yaw(np.stack([a.sum(axis=-1) for a,_,_ in vals]))

def vertex(t,d):
    j=int(np.argmax(d))
    if j==0 or j==len(d)-1:return t[j]
    left,right=t[j]-t[j-1],t[j+1]-t[j]
    ls=(d[j]-d[j-1])/left
    rs=(d[j+1]-d[j])/right
    if ls<=rs:return t[j]
    return t[j]+.5*((ls*right+rs*left)/(ls-rs))
def one(key):
    method,geo,name,sign=key
    site=sites[name]
    t=grid(method)
    val,ang=sweep(t,method,geo,site,sign)
    # A disjoint check samples each cell at a finer phase and angle resolution
    # for the principal methods. Report any advantage of the coarser search.
    check=method in ['pchip','s1']
    if check:
        tc=grid(method,8)
        fine,_=sweep(tc,method,geo,site,sign,24)
    else:
        tc,fine=t,val
    best=tc[fine.argmax(axis=1)]
    guess=np.array([vertex(tc,d) for d in fine])
    # Refine both smooth interior maxima and nonsmooth knots, preserving each incumbent.
    for h in (.01,.001,.0001,.00001):
        local=np.unique(np.clip(np.r_[best,guess,best-h,best+h,guess-h,guess+h],t[0],t[-1]))
        sub,_=sweep(local,method,geo,site,sign)
        best=local[sub.argmax(axis=1)]
        guess=np.array([vertex(local,d) for d in sub])
    report=[]
    for j,orb in enumerate(ORBITS):
        query=np.array([303.5,best[j],reference])
        scores,yaws=sweep(query,method,geo,site,sign,32)
        direct,c0,c1=measure(query,yaws[j],method,geo,site,sign,[orb])[0]
        for k,label in enumerate(['fixed','optimized','reference']):
            hz=direct[k].sum()
            assert abs(hz-scores[j,k])<1.e-8
            report.append(dict(site=name,method=method,geometry=geo,mirror=int(sign),orbit=orb,
                            mode=label,time=query[k],angle=(yaws[j,k]/DEG)%360,drop=hz,shortfall=132-hz,
                            required_startup=138-hz,background=direct[k,0],horizontal=direct[k,1],
                            vertical=direct[k,2],up0=c0[k],up1=c1[k],
                            coarse_gap=scores[j,1]-np.max(val[j]),fine_gap=scores[j,1]-np.max(fine[j])))
    return report

if __name__=='__main__':
    with Pool(3) as pool:
        results=pool.map(one,product(METHODS,GEOS,sites,[False,True]),chunksize=2)
    rows=sum(results,[])
    save('sweep.csv',rows)
    assert min(r['coarse_gap'] for r in rows)>-1e-6
    print('maximum final advantage over coarse grid Hz',round(max(r['coarse_gap'] for r in rows),6))
    print('maximum over fine grid for S1 and PCHIP Hz',round(max(r['fine_gap'] for r in rows if r['method'] in ['s1','pchip']),6))
