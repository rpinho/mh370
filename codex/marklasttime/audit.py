from pathlib import Path
import hashlib, sys
import numpy as np
import pyproj
from scipy.interpolate import CubicHermiteSpline
from scipy.stats import spearmanr
from concurrent.futures import ThreadPoolExecutor

# Ashton et al. Table 2, ECEF km. Table 3 time in seconds since 16:00 UTC.
GES=np.array([-2368.8,4881.1,-3342.0])
KL=np.array([-1293.,6238.3,303.5])
sat0=np.array([[18118.9,38081.8,706.7],[18119.6,38081.5,727.9],
 [18120.3,38081.2,748.7],[18120.9,38080.9,769.2],
 [18121.6,38080.6,789.4],[18122.2,38080.3,809.1],[18122.9,38080.,828.5]])
tg=[13,17,18,18,23,23,32,577,587,664,673,1679,1696,1757,1782,1790,1792]
bto=np.array([14820,14740,14780,14820,14740,14820,14820,14840,14840,
              14840,14860,14920,14860,14860,14920,14940,14920])
C=.299792458 # km per microsecond
def norm(x): return np.linalg.norm(x,axis=-1)
def delay(x,s): return (norm(x-s)+norm(s-GES))*2/C
s_cal=np.stack([np.interp(tg,np.arange(7)*300,a) for a in sat0.T],-1)
bias=bto-delay(KL,s_cal)
B=bias.mean()
# Table 4 and raw epochs, seconds from 00:10:00.
sat=np.array([[18177.5,38051.7,440.],[18178.4,38050.8,390.5]])
vel=np.array([[.00160,-.00151,-.08188],[.00150,-.00158,-.08321]])
t=np.array([569.416,577.443])
S=CubicHermiteSpline([0,600],sat,vel)(t)
linear=sat[0]+t[:,None]/600*(sat[1]-sat[0])
taylor=sat[1]+(t[:,None]-600)*vel[1]
motion=2*.35*(t[1]-t[0])/C
obs=23000-4600
ack=49660-4*7820
def xyz(lat,lon,h):
    a,b=np.deg2rad([lat,lon])
    e2=1-(1-1/298.257223563)**2
    n=6378.137/np.sqrt(1-e2*np.sin(a)**2)
    return np.stack([(n+h)*np.cos(a)*np.cos(b),(n+h)*np.cos(a)*np.sin(b),
                     (n*(1-e2)+h)*np.sin(a)],-1)
def control(seed):
    rng=np.random.default_rng(seed)
    n=10000
    la,lo,h=rng.uniform([-47,75,0],[-15,115,12.5],(n,3)).T
    tr=pyproj.Transformer.from_crs(4979,4978,always_xy=True)
    alt=np.array(tr.transform(lo,la,h*1000)).T/1000
    diff=norm(alt-xyz(la,lo,h)).max()
    assert diff<1e-8
    import math
    independent=np.array([(math.dist(S[0],x)+math.dist(S[0],GES))*2e9/299792458+B
                          for x in alt])
    def model(a,b): return delay(xyz(a,b,h),S[0])+B
    pred=model(la,lo)
    assert np.max(abs(pred-independent))<1e-7
    noisy=independent+rng.normal(0,62,n)
    ok=lambda x: np.mean(abs(x-noisy)<=124)
    rates=ok(pred),ok(model(la,rng.permutation(lo))),ok(pred[rng.permutation(n)])
    assert .94<rates[0]<.97 and max(rates[1:])<.1
    return seed,diff,rates
def controls():
    print('bias mean, sd, iid SE, median',B,bias.std(ddof=1),bias.std(ddof=1)/np.sqrt(17),np.median(bias))
    print('sat states',S,'alt sat differences km',norm(S-linear),norm(S-taylor))
    print('request target slant km', (obs-B)*C/2-norm(S[0]-GES),'motion us',motion)
    assert abs(B+495679)<3
    assert max(norm(S-linear))<.05 and max(norm(S-taylor))<.005
    assert obs==18400 and ack==18380 and abs(ack-obs)<100
    assert abs((49660-obs)/7820-4)<.01
    assert np.allclose(xyz(0,0,0),[6378.137,0,0])
    with ThreadPoolExecutor(3) as pool:
        for row in pool.map(control,[4024,5003,6006]): print('controls',row)
if __name__=='__main__':
    controls()

def audit(i):
    file=Path(f'../../markgrid/src/seeds/s0_{i}.npz')
    digest=hashlib.sha256(file.read_bytes()).hexdigest()
    assert digest==['730615efc3f8bb46e79b70defe03f0b62ad9c0494d111b8c0d0fea404a7d1930',
                    '83818347921a5d000761e32271fa8c11f0c7980a5be8db9d4b026ce95bd25621'][i]
    d=np.load(file)
    a,b,fl=d['arc7_lat'],d['arc7_lon'],d['p'][:,4]
    assert np.isfinite([a,b,fl]).all()
    print(file,digest,len(a),'unique',len(set(zip(a,b))),'FL min med max',np.quantile(fl,[0,.5,1]))
    x=xyz(a,b,10.)
    base=delay(x,S[0])+B-obs
    k=len(a)//10
    top=lambda x: set(np.argsort(abs(x),kind='stable')[:k])
    print('scenario | signed us range p05 median p95 | 2sigma count | rho | top10 retention | best index')
    def report(tag,r,sigma=62):
        print(tag,np.quantile(r,[0,.05,.5,.95,1]).round(3),sum(abs(r)<=2*sigma),
              round(spearmanr(abs(r),abs(base)).statistic,4),round(len(top(r)&top(base))/k,4),np.argmin(abs(r)))
    report('primary',base)
    report('published',base-495679-B)
    report('ground_median',base+np.median(bias)-B)
    for delta in [-30,-10,10,30]: report(f'bias{delta}',base+delta)
    for h in [0,12.5,fl*.03048]:
        report('FL proxy' if np.ndim(h) else f'h{h}',delay(xyz(a,b,h),S[0])+B-obs)
    for tag,s in [('linear',linear),('taylor',taylor)]:
        r=delay(x,s[0])+B-obs
        report(tag,r)
        print('max change us',np.max(abs(r-base)))
    r2=delay(x,S[1])+B-ack
    report('ack',r2,43)
    report('ack_exact',r2-30,43)
    print('ack kinematic guaranteed, possible',sum(abs(r2)+motion<=86),sum(abs(r2)<=86+motion))
    print('request vs ack disagreement stationary',np.quantile(r2-base,[0,.5,1]))
    # Corners monotone in h because satellite above local horizon, bound across clock and orbit.
    assert np.all(delay(xyz(a,b,12.5),S[0])<delay(x,S[0]))
    for j in [0,1]:
        results=np.array([delay(xyz(a,b,h),ss[j])+B+delta-y
           for ss in [S,linear,taylor] for h in [0,12.5] for delta in [-30,30]
           for y in ([obs] if j==0 else [ack,ack+30])])
        hi=results.max(0)+j*motion
        lo=results.min(0)-j*motion
        limit=[124,86][j]
        print('corner',j,'all, interval intersects',sum((hi<=limit)&(lo>=-limit)),sum((lo<=limit)&(hi>=-limit)))
        if j==0: print('maxima',np.quantile(np.maximum(hi,-lo),[.5,.95,1]))
if __name__=='__main__' and '--real' in sys.argv:
    for i in [0,1]: audit(i)
