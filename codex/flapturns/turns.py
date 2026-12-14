"""Run in this directory with Python 3.11+. No dependencies."""
import csv, datetime, hashlib, math, random, statistics as st
from pathlib import Path

def read(name,sha):
    assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==sha
    with open(name) as f: return list(csv.DictReader(f))

D=read('fncm_firstbin.csv','ae6fdf1b1753735fc07fa35efa34d5178284d6a9827cb45b142deaf2e8e34df3')
B=read('bins.csv','5950353a0f3cccace9dddbb06a3ba539d8cd987122b34aec2cf73c680e80cbd4')
t=[]; lat=[]; lon=[]; y={z:{} for z in (52,244,484,1012)}
base=int(D[0]['idx'])
for i,d in enumerate(D):
    assert int(d['idx'])==base+i
    t.append(datetime.datetime.fromisoformat(d['time']).timestamp())
    lat.append(math.radians(float(d['latitude'])))
    lon.append(math.radians(float(d['longitude'])))
    good=all(d[k]=='1' for k in ('ew_qc','ns_qc','depth_qc'))
    assert good==bool(int(d['good']))
    if good and round(float(d['depth_m']))==52:
        y[52][i]=complex(float(d['ew_ms']),float(d['ns_ms']))
for b in B:
    i=int(b['idx'])-base
    z=round(float(b['z']))
    assert i not in y[z] and D[i]['good']=='1'
    y[z][i]=complex(float(b['east']),float(b['north']))
assert all(100<b-a<140 for a,b in zip(t,t[1:]))
def speed(a,b):
    return 6371000*complex((lon[b]-lon[a])*math.cos((lat[b]+lat[a])/2),lat[b]-lat[a])/(t[b]-t[a])
v={i:speed(i-1,i+1) for i in range(1,len(D)-1)}
# Bound complete episodes by navigation only. Treat adjacent turns as ONE event.
E=((48,117),(485,530),(1356,1401))
jumps=[i for i in range(5,len(D)-5) if abs(speed(i-5,i)-speed(i,i+5))>1.5]
assert all(any(a<=i<b for a,b in E) for i in jumps)
print('n',len(D),{k:len(a) for k,a in y.items()},'matched',len(y[52].keys() & y[244].keys()))
for a,b in E:
    k=max(range(a,b),key=lambda i:abs(speed(i-5,i)-speed(i,i+5)))
    print(a,b,D[k]['time'],D[k]['km_center'], 'km, peak delta',round(abs(speed(k-5,k)-speed(k,k+5)),3),'m/s')
def avg(x):return sum(x)/len(x)
def coef(x,u,s,linear=True):
    def detrend(z):
        m=avg(z)
        slope=sum(a*b for a,b in zip(s,z))/sum(a*a for a in s) if linear else 0
        return [a-m-slope*b for a,b in zip(z,s)]
    center=avg(s)
    s=[a-center for a in s]
    h=detrend(x)
    return sum(a.conjugate()*b for a,b in zip(h,detrend(u))),sum(abs(a)**2 for a in h),len(x)
def event(span,start=None,depths=(52,244),shear=False,linear=True,lag=0,width=1,inject=0j):
    a,b=span
    d=(a if start is None else start)-a
    ids=[i for i in range(a,b) if all(i+d in y[z] for z in depths)]
    if len(ids)<8:return None
    x=[speed(i+lag-width,i+lag+width) for i in ids]
    u=[]
    for i,j in zip(ids,x):
        r=[y[z][i+d]+inject*j for z in depths]
        u.append(r[0]-r[1] if shear else avg(r))
    return coef(x,u,[t[i+d]-t[a+d] for i in ids],linear)
def join(R):
    return sum(r[0] for r in R)/sum(r[1] for r in R)
def fmt(z):return '%+.5f %+.5f |%.5f|'%(z.real,z.imag,abs(z))
def q(a,p):
    return sorted(a)[math.ceil(p*len(a))-1]
def controls(spans,seed,local=False):
    # Move complete templates onto contiguous quiet passages, retaining paired currents,
    # missingness, full serial structure and depth dependence of the recipient.
    rng=random.Random(seed)
    pools=[]
    for a,b in spans:
        L=b-a
        offsets=range(1194 if local else 0,len(D)-L+1)
        pool=[]
        for i in offsets:
            if any(i<r+10 and i+L>l-10 for l,r in E): continue
            r=event((a,b),i)
            if r is not None: pool.append((i,L,r))
        pools.append(pool)
    def draw():
        while True:
            rs=[rng.choice(p) for p in pools]
            if all(i+l<=j or j+k<=i for m,(i,l,_) in enumerate(rs) for j,k,_ in rs[:m]):
                return join([r for i,l,r in rs])
    def scramble():
        # Destroy within-window coherence by pairing independent random samples.
        return join([coef([v[i] for i in range(a,b)], rng.sample(matched,b-a),
                          [t[i]-t[a] for i in range(a,b)]) for a,b in spans])
    matched=[(y[52][i]+y[244][i])/2 for i in sorted(y[52].keys()&y[244].keys())]
    if len(spans)==1:
        z=[r[0]/r[1] for i,l,r in pools[0]]
        print('single-event translation count, radial 95%, max',len(z),round(q(list(map(abs,z)),.95),5),round(max(map(abs,z)),5))
        cut=q(list(map(abs,z)),.95)
        print('single-event power at 1,2,4,6,8% (min,max across axes)',[(round(min(p),4),round(max(p),4)) for h in (.01,.02,.04,.06,.08) for p in [[avg([abs(w+h*k)>cut for w in z]) for k in (1,-1,1j,-1j)]]])
        return
    null=[draw() for _ in range(6000)]
    test=[draw() for _ in range(6000)]
    cut=q(list(map(abs,null)),.95)
    def rejection(z):return round(sum(abs(a)>cut for a in z)/len(z),4)
    print('eligible windows',list(map(len,pools)),'null mean',fmt(avg(null)), 'r95',round(cut,5),'resampled exceedance',rejection(test))
    for h in (.0025,.005,.01,.02,.04):
        print('power',h,[rejection([a+k*h for a in test]) for k in (1,-1,1j,-1j)])
    # Deliberate mismatching is a stress test, not an exchangeable null.
    shuffled=[scramble() for _ in range(2000)]
    print('random-pair rms',round(math.sqrt(avg([abs(z)**2 for z in shuffled])),5),
          'r95',round(q(list(map(abs,shuffled)),.95),5),'exceedance',rejection(shuffled))
    # Each current sample scramble requires its own reference scale.
    sc=q(list(map(abs,shuffled)),.95)
    print('random-pair own-cut exceedance',round(avg([abs(scramble())>sc for _ in range(2000)]),4))
    for _ in range(2000):
        (a,b),(i,l,r)=rng.choice(list(zip(spans,[rng.choice(p) for p in pools])))
        beta=complex(rng.uniform(-.1,.1),rng.uniform(-.1,.1))
        assert abs(join([event((a,b),i,inject=beta)])-join([r])-beta)<1e-10
        assert abs(join([event((a,b),i,inject=beta,shear=True)])-join([event((a,b),i,shear=True)]))<1e-10
    return cut,test

print('excluding first episode')
cut2,null2=controls(E[1:],762)
print('full')
cut,null=controls(E,761)
for e in E: controls([e],762)
controls([E[-1]],763,True)
R=[event(e) for e in E]
print('n, leverage, fraction, complex estimate')
for r in R:print(r[2],round(r[1],2),round(r[1]/sum(a[1] for a in R),4),fmt(join([r])))
z=join(R)
print('pooled',fmt(z),'translation tail',round(avg([abs(a)>=abs(z) for a in null]),4),'radius+observed',round(cut+abs(z),5))
for i in range(3):print('omit',i,fmt(join(R[:i]+R[i+1:])))
for kw in [dict(shear=True),dict(depths=(52,)),dict(depths=(244,)),dict(depths=(484,)),dict(depths=(1012,)),dict(linear=False),dict(width=2),dict(lag=-1),dict(lag=1)]:
    r=[event(e,**kw) for e in E]
    print(kw,'pooled',fmt(join([a for a in r if a])),'events',[fmt(join([a])) if a else '-' for a in r])

# Alternate estimator. Compare velocities across the largest contrasts <= 30 min apart.
# No linear background required by algorithm. Each episode gets one vote.
def pair(e,omit_repeats=False):
    a,b=e
    ids=[i for i in range(a,b) if i in y[244] and i in y[52] and
         not (omit_repeats and y[52][i]==y[52].get(i-1))]
    u={i:(y[52][i]+y[244][i])/2 for i in ids}
    ratios=[(u[i]-u[j])/(v[i]-v[j]) for i in ids for j in ids
            if 0<t[i]-t[j]<=1800 and abs(v[i]-v[j])>=1.5]
    return complex(st.median([p.real for p in ratios]),st.median([p.imag for p in ratios])),len(ratios)
for drop in (False,True):
    P=[pair(e,drop) for e in E]
    print('pair estimator, omit repeated 52',drop,[(fmt(w),n) for w,n in P], 'mean',fmt(avg([w for w,n in P])))
print('first episode split',[(a,b,fmt(join([event((a,b))]))) for a,b in [(48,83),(83,117)]])
print('equal weight full events',fmt(avg([join([r]) for r in R])))
print('local ship speed m/s (min,median,max)',[round(f([abs(v[i]) for i in v if D[i]['local']=='1' and i in y[244]]),3) for f in (min,st.median,max)])

# Negative control using shared masks, no assumption that vertical gradients vanish.
def compare(spans,local=False):
    pools=[]
    for a,b in spans:
        L=b-a
        pool=[]
        for i in range(1194 if local else 0,len(D)-L+1):
            if any(i<r+10 and i+L>l-10 for l,r in E): continue
            r=event((a,b),i,shear=True)
            if r is not None:pool.append((i,L,r))
        pools.append(pool)
    obs=join([event(e,shear=True) for e in spans])
    rng=random.Random(788)
    tests=[]
    while len(tests)<5000:
        rows=[rng.choice(p) for p in pools]
        if all(i+l<=j or j+k<=i for m,(i,l,_) in enumerate(rows) for j,k,_ in rows[:m]):
            tests.append(abs(join([r for i,l,r in rows])))
    print('shear',spans,fmt(obs),'r95,tail',round(q(tests,.95),5),round(avg([s>=abs(obs) for s in tests]),4))
compare(E)
compare(E[-1:],True)

# A constant common coefficient is a stringent assumption. Compare first vs held-out.
def contrast():
    rng=random.Random(991)
    a,b=E[0]; L=b-a
    first=[event(E[0],i) for i in range(len(D)-L+1) if not any(i<r+10 and i+L>l-10 for l,r in E)]
    first=[join([x]) for x in first if x is not None]
    delta=abs(join([R[0]])-join(R[1:]))
    # Triangle inequality yields a conservative comparison for independent OR
    # dependent empirical marginals, under transfer of the quiet-window CDFs.
    print('first vs rest separation',round(delta,5),'sum marginal r97.5',round(q(list(map(abs,first)),.975)+q(list(map(abs,null2)),.975),5))
contrast()

# Give local results in physical units and examine transfer from remote episodes.
local=join([R[-1]])
remote=join(R[:2])
speed0=st.median([abs(v[i]) for i in v if D[i]['local']=='1' and i in y[244]])
print('remote to local coefficient difference',fmt(local-remote))
for local_only in [True,False]:
    a,b=E[-1]
    offsets=[i for i in range(1194 if local_only else 0,len(D)-(b-a)+1)
             if not any(i<r+10 and i+b-a>l-10 for l,r in E)]
    records=[(i,event(E[-1],i)) for i in offsets if event(E[-1],i) is not None]
    vals=[join([r]) for i,r in records]
    radius=q(list(map(abs,vals)),.95)
    disjoint=[]
    for i,r in records:
        if not disjoint or i>=disjoint[-1]+b-a: disjoint.append(i)
    print('local-only controls',local_only,'disjoint upper count',len(disjoint),
          'n range',min(r[2] for i,r in records),max(r[2] for i,r in records),
          'tail counts against 0 and remote prediction',sum(abs(w)>=abs(local) for w in vals),
          sum(abs(w)>=abs(local-remote) for w in vals),'of',len(vals))
    print('local conditional gain and transverse projections',[(round(x-radius,5),round(x+radius,5)) for x in (local.real,local.imag)],
          'upper m/s at median local speed',round(speed0*(abs(local)+radius),4))
    print('power 1deg, 2deg, 3deg (- then +)',[[round(avg([abs(w+1j*math.radians(k)*d)>radius for w in vals]),3) for d in [-1,1]] for k in (1,2,3)])

# Sign, background rejection, indexing and equal-depth cancellation checks.
assert len(y[52].keys() & y[244].keys())==766
assert [r[2] for r in R]==[40,30,39]
assert event(E[-1],depths=(1012,)) is None
x=[2+3j,-1j,4-2j,1+4j]; s=[21,29,62,88]
for beta in (1,-1,1j,-1j,.03-.01j):
    assert abs(join([coef(x,[7-4j+j*beta+k*(.7+.3j) for j,k in zip(x,s)],s)])-beta)<1e-12
