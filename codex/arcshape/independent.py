"""Reintegrate controls in Python. No calls to the C++ solver."""
from flight import *
import glide,solve
from scipy.interpolate import CubicHermiteSpline
def integrate(row):
    t=np.array(row['t'])
    angles=np.array(row['x'][:-1])
    hold=row['x'][-1]
    q=replace(Q,glide=angles[0],recovery=t[0]-9.027)
    spl=CubicHermiteSpline(t,angles*D,np.zeros_like(angles))
    def profile(mod,final):
        old=original(mod,final)
        def f(v):
            if v<t[0]:return old(v)
            if v>=t[-1]:return mod.glide*D+(angles[-1]-angles[0])*D,0.
            return float(spl(v)),float(spl(v,1))
        return f
    glide.epochs=solve.epochs=profile
    assert abs(q.sinks()[0]-Q.sinks()[0])<1e-10
    r=simulate(q,hold,step=.5)
    r2=simulate(q,hold,step=.2)
    point=forward(r2,.05)
    offset=np.linalg.norm(delta(END,point))
    alt=np.linalg.norm(delta(point,forward(r,.1)))
    dt=abs(r.t[-1]-r2.t[-1])
    d=trace(q,hold,r2,.1)
    x=delta(END,point)
    vec=delta(ORIGIN,END);vec/=np.linalg.norm(vec)
    pos_error=abs(offset-np.hypot(*row['check'][:2]))
    # Original measured input state, not backsolved from SE.
    first=ORIGIN
    tt=np.linspace(0,DELTA,120)
    h,v,chi,e,n,_=r2.sol(tt)
    second=walk(*first,e,n,h)
    b=np.array([bto(*first,q.h,0),bto(*second,h[-1],DELTA)])-[18400,18380]
    f=np.array(frequency(q,r2,first,second))[:,3]
    sink=np.array([v[0],v[-1]])*np.sin([profile(q,calibrate(q))(u)[0] for u in (0,DELTA)])
    assert max(abs(sink-q.sinks()))/FPM<.1
    assert abs(b[0])<63 and abs(b[1])<43 and max(abs(f))<13
    assert max(abs(d[:,13]))<1 and d[:,9].min()>.1 and d[:,9].max()<2 and d[:,10].max()<1.2
    assert d[:,12].max()<330 and d[:,11].max()<.85 and np.pi*q.turn/(2*q.roll)<6
    print("metrics",dt,alt,pos_error,r2.t[-1]-501,flush=True)
    assert dt<.01 and alt<2 and pos_error<2 and abs(r2.t[-1]-501)<.01
    # Minimum mean horizontal correction at ground level. This is kinematic.
    offset_vec=delta(ORIGIN,point)-delta(ORIGIN,END)
    assert abs(np.linalg.norm(offset_vec)-offset)<.1
    return dict(knots=len(t),recovery=q.recovery,delay=r2.t[-1],along_m=vec@offset_vec,cross_m=offset_vec@[-vec[1],vec[0]],
        miss=offset,integrator_gap_m=pos_error,dt=dt,alt_m=alt,max_n=d[:,9].max(),cas=d[:,12].max(),max_cl=d[:,10].max(),
        max_mach=d[:,11].max(),east_ms=-x[0]/(501-DELTA),north_ms=-x[1]/(501-DELTA),b1=b[0],b2=b[1],f1=f[0],f2=f[1])
original=glide.epochs
if __name__=='__main__':
    rows=[]
    for row in json.load(open('fine.json')):
        rec=integrate(row)
        print(rec['knots'],rec['recovery'],rec['miss'],rec['integrator_gap_m'],flush=True)
        rows.append(rec)
    csvout('replay.csv',rows)
