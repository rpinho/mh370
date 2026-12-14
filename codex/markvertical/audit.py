"""Private vertical consistency test. m, s, positive descent unless labelled."""
import hashlib
from pathlib import Path
import numpy as np
FT=.3048
FPM=FT/60
G=9.80665
def sound(h):
    return np.sqrt(1.4*287.05*np.maximum(216.65,288.15-.0065*h))
def vmo(h):
    assert np.max(h)<11000
    pressure_ratio=(1-.0065*h/288.15)**(G/(287.05*.0065))
    qc=((1+.2*(330*1852/3600/sound(0))**2)**3.5-1)
    return sound(h)*np.minimum(.87,np.sqrt(5*((1+qc/pressure_ratio)**(2/7)-1)))
def quant(x):
    return np.round(np.percentile(x,[0,5,50,95,100]),4).tolist()
def area(w,r,t,up,down,cap):
    # w initial sink, r final sink, up/down magnitudes in g units.
    a,b=up*G,down*G
    assert np.all((r<=w)&(w<=cap)&(w-r<=a*t))
    base=t*r+(w-r)**2/(2*a) # no overshoot below glide sink
    assert np.all(b>=0)
    peak=np.where(b==0,w,np.minimum(cap,(a*b*t+a*w+b*r)/(a+b)))
    rise=(peak-w)**2/(2*np.where(b==0,1,b))
    return base,t*peak-rise-(peak-r)**2/(2*a)
def controls(seed):
    rng=np.random.default_rng(seed)
    n=4096
    w=rng.uniform(70,125,n)
    r=rng.uniform(8,19,n)
    t=rng.uniform(35,48,n)
    cap=rng.uniform(130,200,n)
    up=rng.uniform(.40,1.50,n)
    down=rng.uniform(.2,1,n)
    down[::4]=0  # mixed scalar/vector regression
    lo,hi=area(w,r,t,up,down,cap)
    # Independent numerical integration of pointwise speed envelopes.
    x=np.linspace(0,1,1025)
    tau=t[:,None]*x
    U=np.minimum(np.minimum(w[:,None]+G*down[:,None]*tau,cap[:,None]),r[:,None]+G*up[:,None]*(t[:,None]-tau))
    L=np.maximum(r[:,None],w[:,None]-G*up[:,None]*tau)
    def integrate(y):
        return t*(y[:,1:-1].sum(axis=1)+(y[:,0]+y[:,-1])*.5)/(len(x)-1)
    err=max(abs(integrate(U)-hi).max(),abs(integrate(L)-lo).max())
    assert err<.02
    alpha=rng.uniform(.001,.999,n)[:,None]
    y=integrate(U*alpha+L*(1-alpha))
    assert np.all((lo<=y)&(y<=hi))
    impossible=np.where(rng.uniform(size=n)>.5,integrate(L)-1,integrate(U)+1)
    assert not np.any((lo<=impossible)&(impossible<=hi))
    scrambled=rng.permutation(y)
    # Scrambles often remain admissible. Require agreement with numerical referee.
    test=(lo<=scrambled)&(scrambled<=hi)
    assert np.array_equal(test,(integrate(L)<=scrambled)&(scrambled<=integrate(U)))
    assert np.isclose(vmo(0),330*1852/3600)
    # Known loss from constant speed and drag. Bound must attain equality.
    speeds=rng.uniform(170,240,n)
    dw=rng.uniform(.05,.5,n)
    loss=speeds*45*dw
    assert np.allclose(drag_floor(loss,speeds,speeds,speeds),dw)
    assert np.isclose(area(100,10,45,1,0,100)[1],4500-90**2/(2*G))
    print('control',seed,n,'recovered',n,'impossible accepted',0,'scrambled admissible',sum(test),'max error m',round(err,5))
def drag_floor(height,v0,vf,vmax):
    return np.maximum(0,(height+(v0**2-vf**2)/(2*G))/(45*vmax))
for seed in [19,37,45]: controls(seed)
# Independent BFO table arithmetic, using published Hz boundaries.
for name,hz,expected in [('warm',[[28,193],[-150,9]],[[3900,14800],[14800,25300]]),
                         ('no drift',[[164,210],[-20,26]],[[2900,6800],[13800,17600]])]:
    limits=np.round((np.array([260,280])-np.asarray(hz)[:,::-1])/1.7)*100
    assert np.array_equal(limits,expected)
    print(name,limits.tolist())
def load(i):
    file=Path(f's0_{i}.npz')
    print(file,hashlib.sha256(file.read_bytes()).hexdigest())
    p=np.load(file)['p']
    assert p.shape==[(2822,7),(2907,8)][i] and np.isfinite(p).all()
    return p
p=load(0)
v=p[:,3]*sound(p[:,4]*100*FT)
w=v/np.hypot(1,p[:,-2])/FPM
print('steady glide ft/min',quant(w),'inside A, B',sum((2900<=w)&(w<=14800)),sum((13800<=w)&(w<=25300)))
print('minimum speed for B at LD15 kt',13800*FPM*np.hypot(1,15)*3600/1852)
p=load(1)
cruise,rec=p[:,4]*100*FT,p[:,5]*100*FT
loss=cruise-rec
print('loss ft',quant(loss/FT),'mean ft/min',quant(loss/45/FPM))
# r based on VMO at recovery, steady unpowered glide at input L/D.
r=vmo(rec)/np.hypot(1,p[:,-2])
print('end sink ft/min',quant(r/FPM))
pairs=[(2900,13800),(4600,15400),(6800,17600),(3900,14800),(8850,19550),(14800,25300)]
for a,b in pairs:
    wab=(a+b)/2*FPM*8
    w=b*FPM
    print('pair',a,b,'delta g',round((b-a)*FPM/8/G,4),'loss AB ft',round(wab/FT,2))
    for first,t in [(True,37),(False,45)]:
        left=loss-(wab if first else 0.)
        def ok(lo,hi):
            return int(np.count_nonzero((left>=lo)&(left<=hi)))
        # Immediate linear pullout over adjustable duration, followed by steady glide.
        counts=[ok(t*r+(w-r)**2/(2*G),t*(w+r)/2),ok(t*r,t*w)]
        for up,down,cap in [(1,0,b),(.5,.68,30000),(1,.68,30000),(1,1,40000),(1.5,1,40000)]:
            counts.append(ok(*area(w,r,t,up,down,cap*FPM)))
        print('  start',('A' if first else 'B'),'counts linear_1g,mono_ideal,mono_1g,peak30_.5g,peak30_1g,peak40_1g,peak40_1.5g',counts)
# For fixed mid pair and first time origin, vary speed and prior loss.
for prior in [0,2000,4000,6000]:
    need=loss-prior*FT-8*14200*FPM
    for end in [0,2000,3000]:
        w=19550*FPM
        rr=end*FPM
        out=[]
        for cap in [19550,25000,30000,35000,40000]:
            lo,hi=area(w,rr,37,1,.68,cap*FPM)
            out.append(int(np.sum((lo<=need)&(need<=hi))))
        print('mid pair A prior ft',prior,'end fpm',end,'counts cap 19.55/25/30/35/40',out)
# Other test, energy conservation. Conservative path length <= Vmax * duration.
for prior in [0,2000,4000,6000]:
    h=cruise-prior*FT
    for initial in ['cruise',200,160]:
        v0=p[:,3]*sound(h) if initial=='cruise' else initial
        for final in ['VMO','Mach only']:
            vmax=.87*sound(rec)
            vf=vmo(rec) if final=='VMO' else vmax
            minDW=drag_floor(h-rec,v0,vf,vmax)
            print('prior',prior,'initial',initial,'end',final,'D/W lb',quant(minDW),'fail L/D>=15,L/W<=2.5',sum(minDW>2.5/15))
