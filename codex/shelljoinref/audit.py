from pathlib import Path
import ctypes as ct, os, hashlib, io, zipfile
import numpy as np
from PIL import Image

root=Path(os.environ["USF"])
for row in Path('hashes.txt').read_text().splitlines():
    h,f=row.split('  ')
    with (root/f).open('rb') as stream:
        assert hashlib.file_digest(stream,'sha256').hexdigest()==h
print('All input hashes verified')
tracks=np.memmap('dump.bin',dtype=float,mode='r',shape=(50000,309,3))
t=tracks[:,:,2]
def read(name,col=(0,1)):
    return np.loadtxt(root/(name+'.csv'),skiprows=1,delimiter=',',usecols=col)
s=read('DTWscore_fromFeb25')
iso=read('Isotope_day_interpolate',(2,3))
assert np.array_equal(iso[:,1],np.arange(155))
iso=iso[:,0]
n=len(t)
ix=np.arange(n)
assert np.array_equal(np.sort(s[:,0]),ix+1) and (s[1:,1]>=s[:-1,1]).all()
d=s[np.argsort(s[:,0]),1]
top=s[:5,0].astype(int)-1

def dtw(a,b,r=3):
    a=np.ascontiguousarray(a,dtype='d')
    b=np.ascontiguousarray(b,dtype='d')
    assert a.ndim==2 and b.shape==(a.shape[1],) and len(b)<=155
    out=np.empty(len(a))
    fn(len(a),len(b),r,*[ct.c_void_p(x.ctypes.data) for x in [a,b,out]])
    return out
fn=ct.CDLL('./dtw.so').dtw
fn.restype=None

def box(a,r):
    w=np.lib.stride_tricks.sliding_window_view(np.pad(a,[(0,0)]*(a.ndim-1)+[(r,r)],mode='edge'),2*r+1,axis=-1)
    return w.min(-1),w.max(-1)
def gap(l,h,p,q):
    return np.maximum(0,np.maximum(p-h,l-q))
def lb(l,h,p,q):
    return np.sqrt(np.nansum(gap(l,h,p,q)**2,axis=-1))

# Independent vectorized full DP with explicit mask, and random-envelope regression.
rng=np.random.default_rng(18204)
a=rng.normal(size=(4096,19))
b=rng.normal(size=19)
for r in [0,3,18]:
    cost=np.full((20,20,len(a)),np.inf)
    cost[0,0]=0
    for i in range(1,20):
        for j in range(1,20):
            if abs(i-j)<=r:
                cost[i,j]=np.min([cost[i-1,j-1],cost[i-1,j],cost[i,j-1]],axis=0)+(a[:,i-1]-b[j-1])**2
    z=dtw(a,b,r)
    assert np.allclose(z,np.sqrt(cost[-1,-1]),rtol=0,atol=1e-10)
    assert (lb(a,a,*box(b,r))<=z+1e-10).all()
assert np.array_equal(dtw(np.tile(iso,(10,1)),iso),np.zeros(10))
print('4096 random pairs at each radius 0/3/18 verified DP and lower bound')

with zipfile.ZipFile(root/'Lepas supplemental Commons.docx') as doc:
    img=np.asarray(Image.open(io.BytesIO(doc.read('word/media/image5.png'))))[:,:,:3]
assert img.shape==(2070,3993,3)
colors={2632:[29,50,247],2410:[229,19,13],3003:[51,208,20],7228:[233,157,11],3306:[162,82,191]}
assert np.array_equal(top+1,list(colors))
# Coordinate calibration via axes. Drop both endpoints and any column with occlusion.
def trace(rgb):
    p,q=np.full((2,155),np.nan)
    for day in range(1,154):
        x=round(3752-day*22.806)
        y=np.where(np.all(img[300:1830,x-2:x+3]==rgb,axis=2))[0]
        if x<650: y=y[y>=470]  # mask legend, including its colored keys
        if len(y):
            p[day],q[day]=28-y.max()/170,28-y.min()/170
    return p,q
curves={i:trace(color) for i,color in colors.items()}
p,q=trace([11,10,11])
print('S4 black trace vs CSV, visible days, days >0.3 C off',np.isfinite(p).sum(),(gap(p,q,iso,iso)>.3).sum())
assert np.isfinite(p).sum()>=120 and (gap(p,q,iso,iso)>.3).sum()<=6
for i,(p,q) in curves.items():
    assert np.nanmax(q[145:])<25.3
print('S4 ID, usable days, printed score, lower bound allowing an extra 0.30 C each side')
for i,(p,q) in curves.items():
    print(i,np.isfinite(p).sum(),d[i-1],round(lb(p-.3,q+.3,*box(iso,3)),6))
print('distinct launch coordinates',len(np.unique(tracks[:,0,:2],axis=0)))
assert np.array_equal(tracks[:7*6233,0],tracks[6233:8*6233,0])
assert (tracks[:-6233,0]!=tracks[6233:,0]).any(1).sum()==135
print('missing SST tracks',np.isnan(t).any(1).sum(),'infinite scores',np.isinf(d).sum())
for name in ['Jan17','Feb25','Apr5']:
    score=read('DTWscore_from'+name)
    x=score[np.argsort(score[:,0]),1]
    x=np.where(np.isfinite(x),x,np.mean(x[np.isfinite(x)]))
    ac=np.fft.irfft(abs(np.fft.rfft(x-x.mean()))**2)
    m=ac[500:25000].argmax()+500
    print(name,'circular ACF lag 1 / 6233 / maximum lag in 500..24999',round(ac[1]/ac[0],5),round(ac[6233]/ac[0],5),m,round(ac[m]/ac[0],5))

for half in [0,2,6]:
    lo,hi=[x[:,::2] for x in box(t,half)]
    lower=lb(lo,hi,*box(iso,3))
    print('SST allowance +/- days',half/2,'min LB, particle, count published below',round(lower.min(),8),1+lower.argmin(),sum(d<lower.min()))
    assert lower.min()>d[top].max()
    if half==6:
        print('S4 ID, min conflicting dates (>0.50 C), same ID conflicts, best max gap (C)')
        for i,(p,q) in curves.items():
            delta=gap(lo,hi,p,q)
            mismatch=(delta>.5).sum(1)
            print(i,mismatch.min(),mismatch[i-1],round(np.nanmax(delta,1).min(),5))
            assert mismatch.min()>0
        # Simulated plotted curves from known particles, with a single arbitrary choice
        # inside ±3 days per date, color dropout, finite resolution and temperature noise.
        ids=rng.choice(np.flatnonzero(np.isfinite(t).all(1)),4096,replace=False)
        days=np.arange(155)*2
        sampled=t[ids[:,None],np.clip(days+rng.integers(-6,7,size=(4096,155)),0,308)]
        y=np.round(sampled+rng.uniform(-.28,.28,size=sampled.shape),2)
        y[rng.random(y.shape)<.18]=np.nan
        def accepts(u):
            return ((gap(lo[ids],hi[ids],u,u)>.5).sum(1)==0).sum()
        res=[int(accepts(x)) for x in (y,np.roll(y,1,axis=0),np.take_along_axis(y,rng.random(y.shape).argsort(1),axis=1))]
        print('4096 true pairs, wrong pairs, scrambled times accepted',res)
        assert res==[4096,0,0]

# Daily conventions. For the correlation screen impute only the final score (mean)
# for incomplete tracks. Exact agreement and minima always use complete cases.
base=t[:,::2]
avg=base.copy()
avg[:,:-1]=(t[:,:-1:2]+t[:,1::2])/2
noon=np.column_stack([t[:,1::2],t[:,-1]])
def orderings():
    yield 'ID=file',ix
    yield 'score-file row',np.argsort(s[:,0])
    yield 'inverse score-file row',s[:,0].astype(int)-1
    for k in [0,1]:
        p=np.argsort((ix+k).astype(str))
        yield f'lex{k}',p
        yield f'invlex{k}',np.argsort(p)
    for width in range(2,n):
        if n%width==0:
            yield f'transpose_{width}',ix.reshape(-1,width).T.ravel()
    yield 'repeat-transpose',np.r_[ix[:8*6233].reshape(8,-1).T.ravel(),ix[8*6233:]]
    for key,v in [('start',tracks[:,0]),('end',tracks[:,-1])]:
        for j,name in enumerate(['lon','lat','sst']):
            yield key+name,np.argsort(v[:,j],kind='stable')
            yield 'inv'+key+name,np.argsort(np.argsort(v[:,j],kind='stable'))
        for j,k in [(0,1),(1,0)]:
            yield key+str(j)+str(k),np.lexsort((v[:,j],v[:,k]))
def norm(x):
    x=x.copy()
    x[~np.isfinite(x)]=np.mean(x[np.isfinite(x)])
    x-=x.mean()
    return x/np.sqrt(np.sum(x*x))
def screen(z):
    u=norm(z)
    v=norm(d)
    direct=np.sum(u*v)
    found=[]
    for key,order in orderings():
        for rev in [False,True]:
            p=order[::-1] if rev else order
            for shift in [-1,0,1]:
                w=np.roll(p,shift)
                eq=(np.abs(z[w]-d)<1e-6).sum()
                found.append((float(np.sum(u[w]*v)),int(eq),key,rev,shift))
    return round(float(direct),6),len(found),max(r[1] for r in found),max(found)
for label,series,target in [('00',base,iso),('12+last',noon,iso),('mean',avg,iso),('00dropLast',base[:,:-1],iso[:-1]),('00dropFirst',base[:,1:],iso[1:])]:
    complete=np.isfinite(series).all(1)
    scores=np.full(n,np.nan)
    scores[complete]=dtw(series[complete],target)
    assert np.all(scores[complete]+1e-9>=lb(series[complete],series[complete],*box(target,3)))
    print(label,'complete',sum(complete),'min',round(np.nanmin(scores),6),'ID',np.nanargmin(scores)+1)
    print('top five by published ID',np.round(scores[top],5))
    print('ID r, mappings tested, most agreements at 1e-6, best correlation tuple',screen(scores))
    # Optimal order-preserving pairing on equal-sized subsets is a diagnostic only.
    finite=np.sort(scores[complete])
    k=np.searchsorted(finite,d[np.isfinite(d)])
    near=np.minimum(abs(finite[np.maximum(k-1,0)]-d[np.isfinite(d)]),abs(finite[np.minimum(k,len(finite)-1)]-d[np.isfinite(d)]))
    print('published finite with any match within 1e-6',sum(near<1e-6))

# Score join controls use deterministic continuous values on 96 sample IDs.
sample=rng.choice(n,size=96,replace=False)
u=rng.normal(size=n)
test=[]
for key,p in orderings():
    for order in (p,p[::-1]):
        for k in (-1,0,1):
            expected=order[(sample-k)%n]
            assert np.array_equal(expected,np.roll(order,k)[sample])
            test.append(expected)
bank=np.unique(test,axis=0)
count=0
wrong=0
for _ in range(2048):
    ref=rng.integers(len(bank))
    labels=u[bank[ref]]
    assert np.flatnonzero((np.abs(u[bank]-labels)<1e-6).all(1)).tolist()==[int(ref)]
    count+=1
    wrong+=int((np.abs(u[bank]-rng.permutation(labels))<1e-6).all(1).any())
assert wrong==0
print('distinct order hypotheses on sample',len(bank),'injections recovered',count,'scrambles accepted',wrong)
