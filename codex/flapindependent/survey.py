import numpy as np
d=np.load("prior.npz")
n=1731468-1711961
assert all(len(d[k])==n for k in d)
assert np.all((d['POSITION_QC']==1)&(d['TIME_QC']==1))
t=np.rint((d["time"]-d['time'][0])*86400)
assert np.all(np.diff(t)>0)
lat,lon=np.radians(d['LATITUDE'].astype(float)),np.radians(d['LONGITUDE'].astype(float))
def delta(i,j):
    return 6371000*((lat[j]-lat[i])+1j*(lon[j]-lon[i])*np.cos((lat[j]+lat[i])/2))
def gps(w=1,lag=0):
    i=np.arange(w,n-w)
    dt=t[i+w]-t[i-w]
    ok=abs(dt-240*w)<50*w
    out=np.full(n,np.nan+0j)
    out[i[ok]]=delta(i[ok]-w,i[ok]+w)/dt[ok]
    return np.roll(out,-lag)
s=gps()
good=(d['DEPH_QC']==1)&(d['EWCT_QC']==1)&(d['NSCT_QC']==1)
z=np.rint(d['DEPH']).astype(float)
o=d['NSCT'].astype(float)+1j*d['EWCT'].astype(float)
assert np.isfinite(o[good]).all()
water=np.full((n,21),np.nan+0j)
rows,k=np.where(good&(z<=532))
bins=((z[rows,k]-52)/24).astype(int)
assert np.all(z[rows,k]==52+24*bins)
water[rows,bins]=o[rows,k]
i=np.repeat(np.arange(n),22)
j=i+np.tile(np.arange(2,24),n)
i,j=i[j<n],j[j<n]
r=abs(delta(i,j)); h=t[j]-t[i]
ds=s[j]-s[i]
mask=(abs(ds)>3)&(r<2500)&(h<=2700)
i,j,r,h,ds=[a[mask] for a in (i,j,r,h,ds)]
du=water[j]-water[i]
m=np.isfinite(du).sum(1)
slow=np.minimum(abs(s[i]),abs(s[j]))
opp=(s[i]*s[j].conj()).real/np.maximum(1e-9,abs(s[i])*abs(s[j]))
bend=np.maximum(abs(s-gps(lag=-1)),abs(s-gps(lag=1)))
db=np.maximum(bend[i],bend[j])
day=(t[i]//86400).astype(int)
def select(radius=1500,b=.6,v=3,angle=-.8):
    return (db<b)&(opp<angle)&(slow>v)&(m>=5)&(r<radius)
def code(z):return '%+.5f%+.5fi'%(z.real,z.imag)
def fit(sel,speed=s,obs=du,show=False):
    sel=sel&np.isfinite(speed[j]-speed[i])
    x=speed[j[sel]]-speed[i[sel]]
    u=obs[sel]
    if u.ndim==2:u=np.nanmean(u,axis=1)
    w=day[sel]; days=np.unique(w)
    slopes=[]
    for d0 in days:
        ix=w==d0
        z0=np.vdot(x[ix],u[ix])/np.vdot(x[ix],x[ix]).real
        slopes.append(z0)
        if show:print(d0,sum(ix),i[sel][ix].min(),j[sel][ix].max(),round(np.median(abs(x[ix])),2),code(1-z0))
    slopes=np.array(slopes)
    return 1-slopes
primary=select()
assert primary.sum()==117 and np.unique(day[primary]).size==7
assert np.all(h[primary]<=2700)
def coordinates(v):
    return np.abs(v),np.angle(v,deg=True)
def show(v):
    a,b=coordinates(v)
    return code(v)+' |K| %.5f angle %.4f deg'%(a,b)
def ci(v):
    return ' '.join('%.5f..%.5f'%tuple(np.percentile(x,[2.5,97.5])) for x in (v.real,v.imag,*coordinates(v)))
def bootstrap(k):
    rng=np.random.default_rng(723455)
    return rng.choice(k,(50000,len(k))).mean(1)
days=np.unique(day[primary])
J=np.mean([np.sum(abs(ds[primary&(day==a)]))/np.sum(abs(ds[primary&(day==a)])**2) for a in days])

# Counterfactual tests, retaining the full time spacing of each group.
# Place each episode onto a different continuous steady passage, preserve depth
# correlation and match physical depths there, using the original ship template.
def quiet(seed):
    rng=np.random.default_rng(seed)
    means=[]; sizes=[]
    for a in days:
        sel=primary&(day==a)
        lo=min(i[sel]); L=max(j[sel])-lo+1
        good_gps=(bend<.3)&(abs(s)>3)
        candidates=np.where(np.convolve(good_gps,np.ones(L),mode='valid')==L)[0]
        candidates=candidates[np.abs(t[candidates]-t[lo])>86400]
        offsets=rng.choice(candidates,5000)-lo
        ii=offsets[:,None]+i[sel]
        jj=offsets[:,None]+j[sel]
        x=ds[sel]
        u=water[jj]-water[ii]
        counts=np.isfinite(u).sum(2)
        valid=counts>=5
        avg=np.nansum(u,axis=2)/np.maximum(counts,1)
        keep=valid.sum(1)>=np.ceil(sel.sum()/2)
        estimates=((avg*valid)@x.conj())[keep]/(valid@(abs(x)**2))[keep]
        means.append(rng.choice(estimates,5000))
        sizes.append(len(np.unique(offsets[keep])))
    return np.mean(means,axis=0),sizes
null,sizes=quiet(991)
other,_=quiet(992)
cut=np.percentile(abs(null),95)
print('quiet eligible distinct sampled passages',sizes,'r95',round(cut,6),'exceedance',np.mean(abs(other)>cut))
for amplitude in (.002,.005,.01,.02,.03):
    print('power at',amplitude,[round(float(np.mean(abs(other+amplitude*g)>cut)),4) for g in (1,-1,1j,-1j)])
rng=np.random.default_rng(8891)
# Generated observations via the forward relationship, one depth per episode
# with a different constant ocean vector at each depth. No observed current used.
for _ in range(2000):
    target=1+rng.normal(0,.02)+1j*rng.normal(0,.03)
    true=rng.normal(size=21)+1j*rng.normal(size=21)
    ix=np.r_[i[primary],j[primary]]
    ship=s[ix,None]
    simulated=ship+target*(true-ship)
    raw=np.full(du.shape,np.nan+0j)
    raw[primary]=np.where(np.isfinite(du[primary]),np.diff(np.split(simulated,2),axis=0)[0],np.nan)
    assert np.max(abs(fit(primary,obs=raw)-target))<1e-12

K=fit(primary,show=True); kh=K.mean()
print('range/median distance m, elapsed s, shared depths, speed contrast')
for a in (r,h,m,abs(ds)):
    print(np.round(np.percentile(a[primary],[0,50,100]),3))
print('main',show(kh),'bootstrap Re Im magnitude angle',ci(bootstrap(K)))
print('quiet exceedances vs fitted coefficient',np.sum(abs(other)>=abs(kh-1)),'of',len(other))
# Exact, independent sign assignment per episode. The global radial test uses
# the mean complex displacement from 1. Symmetry is an assumption.
from itertools import product
signs=np.array(list(product([-1,1],repeat=len(K))))
z0=(signs@(K-1))/len(K)
print('sign null as or more extreme',np.sum(abs(z0)>=abs(kh-1)-1e-12),'/',len(z0))
print('leave-one-out estimates',[code(np.delete(K,k).mean()) for k in range(len(K))])
print('template multiplier J',round(float(J),6))
for A in (0,.025,.05,.10,.15,.20,.25):
    for eps in (0,.1):
        a=J*A; b=J*2*eps
        rho=(abs(kh)*a+abs(kh-1)*b)/(1-a-b)
        print('max ocean change, GPS error per fix (m/s), K radius, max angle error deg',A,eps,round(float(rho),5),round(float(np.degrees(np.arcsin(rho/abs(kh)))),4))

for kw in (dict(radius=500),dict(radius=1000),dict(radius=2500),dict(b=.3),dict(b=10),dict(v=0,angle=1)):
    sel=select(**kw); k=fit(sel)
    print(kw,sel.sum(),len(k),show(k.mean()),ci(bootstrap(k)))
for w,l in ((1,-1),(1,1),(2,0),(3,0)):
    print('GPS width,lag',w,l,show(fit(primary,gps(w,l)).mean()))
for a,b in ((0,1),(0,7),(7,14),(14,21)):
    sub=du[:,a:b]
    sel=primary&(np.isfinite(sub).sum(1)>=min(2,b-a))
    k=fit(sel,obs=sub)
    print('depth',a*24+52,(b-1)*24+52,sel.sum(),len(k),show(k.mean()))
sub=du[:,:7]; deep=du[:,14:]
sel=primary&(np.isfinite(sub).sum(1)>=2)&(np.isfinite(deep).sum(1)>=2)
shear=np.zeros(len(i),dtype=complex)
shear[sel]=np.nanmean(sub[sel],1)-np.nanmean(deep[sel],1)
ctrl=fit(sel,obs=shear)-1
print('shallow minus deep K displacement, bootstrap',len(ctrl),code(ctrl.mean()),ci(bootstrap(ctrl)))
# Robust alternative: one nearest pair per day or component median of all
# individual depth-wise ratios within each day. Each episode contributes once.
for nearest in (True,False):
    vals=[]
    for a in days:
        ids=np.where(primary&(day==a))[0]
        if nearest:ids=ids[[np.argmin(r[ids])]]
        k=1-du[ids]/ds[ids,None]
        vals.append(np.nanmedian(k.real)+1j*np.nanmedian(k.imag))
    print('median ratios nearest only',nearest,show(np.mean(vals)))

# Randomly rotate the ship contrasts by one common angle per episode.
# The amplitude distribution remains empirical but the alignment is destroyed.
phase=rng.uniform(-np.pi,np.pi,(10000,len(K)))
scram=(np.exp(1j*phase)@(K-1))/len(K)
print('episode phase scramble exceedances',np.sum(abs(scram)>=abs(kh-1)),'/',len(scram))
print('minimum maximum ocean difference required for K=1 m/s',round(float(abs(kh-1)/J),4))
for D in (.025,.05,.10):
    a=.1*J; b=.2*J
    rho=(a*abs(kh)+b*abs(kh-1)+2*D*J)/(1-a-b)
    print('ocean .1, proxy .1, additive per observation',D,'radius',round(float(rho),5))

# Negative-control counterexample: true current tracks ship, with perfect instrument.
assert np.allclose(fit(primary,obs=(1-kh)*ds),kh)
# Empirical cross-check of bound for adversarial perturbation draws.
for _ in range(2000):
    A,eps,D=.1,.1,.05
    a,b=A*J,2*eps*J
    true=1.01+.03j
    dT=A*np.exp(1j*rng.uniform(-np.pi,np.pi,len(ds)))
    dS=ds+2*eps*np.exp(1j*rng.uniform(-np.pi,np.pi,len(ds)))
    dO=(1-true)*dS+true*dT+2*D*np.exp(1j*rng.uniform(-np.pi,np.pi,len(ds)))
    estimate=fit(primary,obs=dO).mean()
    bound=(abs(estimate)*a+abs(estimate-1)*b+2*D*J)/(1-a-b)
    assert abs(estimate-true)<=bound+1e-12
print('reciprocal principal track bearings modulo 180 deg')
print([round(float(np.degrees(np.angle(np.mean(ds[primary&(day==a)]**2)))/2%180),1) for a in days])
print('first four and last three episodes',show(K[:4].mean()),show(K[4:].mean()))
print('unique observation count',np.unique(np.r_[i[primary],j[primary]]).size)
