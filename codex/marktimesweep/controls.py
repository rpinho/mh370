from certify import *
import sweep as S
from copy import deepcopy
rows=json.loads(Path('cert.json').read_text())
rng=np.random.default_rng(24480469)
def adversarial(row):
    l,r=Q(row['l']),Q(row['r'])
    C,b=slot(l,r)
    E,J=map(float,cases[row['label']])
    n=80
    p=rng.uniform(size=n)
    p[:16]=np.tile([0,1,.5,1e-7],4)
    tau=float(l)+float(r-l)*p
    T=tau[:,None]+[0.,8.027]
    pos=S.F.rotate(S.f(T)-np.r_[S.data[-1,:2]+S.end,0],145)
    vel=S.F.rotate(S.f(T,1),145)
    value=(1-p)*float(b[0])+p*float(b[1])+sum(abs(float(c)) for c in C)*J*float(r-l)**2/8
    for k,c in enumerate(C):
        i=int(l+k*delay)
        jerk=rng.uniform(-J,J,n)
        jerk[:16]=np.repeat([J,-J,J,-J],4)
        cent=rng.uniform(-1,1,n)
        cent[:16]=np.repeat([1.,1.,-1.,-1.],4)
        a=cent*(6-np.abs(jerk)/2)-jerk/2
        assert np.max(np.abs(np.r_[a,a+jerk]))<=6+1e-14
        h0,h1=rng.uniform(-E,E,(2,n))
        h0[:16]=-np.sign(cent[:16])*E;h1[:16]=np.sign(cent[:16])*E
        h0+=float(H[i]);h1+=float(H[i+1])
        def speed(x):return h1-h0+a*(x-.5)+jerk*(3*x**2-1)/6
        u=T[:,k]-i
        pos[:,k,2]=h0+(h1-h0)*u+a*(u**2-u)/2+jerk*(u**3-u)/6
        vel[:,k,2]=speed(u)
        assert np.max(vel[:,k,2])<0
        value+=float(c)*((1-p)*speed(float(l+k*delay-i))+p*speed(float(r+k*delay-i)))
    obs=S.F.exact(*S.site,pos,vel,'hermite')[1,:,0]-S.F.exact(*S.site,pos,vel,'linear')[1,:,1]
    assert np.all(obs<=value)
    return np.min(value-obs)
marg=[adversarial(r) for r in rows]
print(80*len(rows),'local cubic injections, including',16*len(rows),'knot, midpoint and cap adversaries; minimum envelope excess',round(min(marg),8))
# Direct calibration using the archived splice at the original time.
with open('../../marksplice/src/exact.csv') as h:
    exact={Q(a[0]):list(map(Q,a[1:])) for a in list(csv.reader(h))[1:]}
fr,clock=S.direct(303.5,*[np.array([float(exact[t][i]) for t in setT(Q('303.5'))]) for i in [0,1]])
assert abs(fr[:,0].min()-fr[:,1].max()-132.1000002)<1e-6 and clock<1
for i in range(3):
    test=deepcopy(rows)
    if i==0:test.pop(0)
    if i==1:test[0]['cert'][0]['L']['298']='500'
    if i==2:test[0]['cert'].pop()
    try:verify(test)
    except AssertionError:pass
    else:raise AssertionError('control missed')
print('three altered certificates rejected; 303.5 s known contrast reproduced')
# Baseline cap diagnostic on the complete local interval by Bernstein conversion.
from scipy.interpolate import PPoly
from math import comb
z=PPoly.from_spline(S.spline)
def absbound(d):
    b=z.derivative(d)
    bounds=[]
    for l,r,a in zip(b.x,b.x[1:],b.c.T):
        if l<298 or r>317 or r==l:continue
        assert r-l<=1
        f=len(a)-1
        for k in range(f+1):
            bounds.append(abs(sum(comb(k,j)/comb(f,j)*(r-l)**j*a[-1-j] for j in range(k+1))))
    return max(bounds)
print('quintic conservative coefficient maxima, a and j',round(absbound(2),7),round(absbound(3),7))

for d in [2,3]:
    extrema=z.derivative(d+1).roots(extrapolate=False)
    u=np.r_[298.,317.,extrema[(extrema>298)&(extrema<317)]]
    print('quintic derivative',d,'numerical peak',round(abs(z(u,nu=d)).max(),7))
for t,w in [(303.097,0),(303.231,.4999)]:
    for threshold in [132.101,133.001]:
        fit,seq=S.cost(t,w,32,threshold)
        if fit:
            assert fit['contrast']>threshold-.0001
            print('numeric headroom sensitivity',t,threshold,'jerk',round(fit['J'],7),'timing',round(fit['clock'],7))
        else:print('numerical family infeasible for',t,threshold)
