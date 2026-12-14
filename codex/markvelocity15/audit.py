import numpy as np,csv,json,zipfile
from scipy.integrate import solve_ivp
from numpy.linalg import norm
from numpy.polynomial import Polynomial
g=9.80665
up=np.array([0.,0.,1.])

def impact(H,d,a):
    # H - d*t + a*t²/2 is an upper bound on altitude.
    disc=d*d-2*a*H
    return np.where((d>0)&(disc>=0),2*H/(d+np.sqrt(np.maximum(disc,0))),np.inf)
def speed_limit(H,s):return np.sqrt(s*s+2*g*H)
def cap_for_range(H,d,s,X):
    T=X/speed_limit(H,s)
    switch=2*H/d
    return np.where(T<switch,2*(d*T-H)/T**2,d*d/(2*H))
def az(v):return np.rad2deg(np.arctan2(v[0],v[1]))%360
def state(v,a):
    h=norm(v[:2])
    rate=(v[1]*a[0]-v[0]*a[1])/h**2
    return dict(horizontal=h,down=-v[2],speed=norm(v),heading=az(v),dive=np.rad2deg(np.arctan2(-v[2],h)),
        turn_deg_s=np.rad2deg(rate),up_accel=a[2],specific_g=norm(a+up*g)/g,
        horizontal_radius_m=h/abs(rate),spatial_radius_m=norm(v)**3/norm(np.cross(v,a)))
def advance(x,v,a,b,T):
    return x+v*T+(2*a+b)*T*T/6,v+.5*(a+b)*T
def controls():
    rng=np.random.default_rng(62047)
    H=rng.uniform(90,450,8192)
    d=rng.uniform(40,260,len(H))
    a=rng.uniform(-g,3*g,len(H))
    s=rng.uniform(280,360,len(H))
    T=impact(H,d,a)
    valid=np.isfinite(T)
    assert valid.sum()>4096
    roots=(d[valid]-np.sqrt(d[valid]**2-2*a[valid]*H[valid]))/a[valid]
    assert abs(T[valid]-roots).max()<1e-8
    t=T[valid]
    # At the claimed deadline, a linear ramp beneath the cap must already land.
    A=a[valid]-rng.uniform(.1,12,len(t));B=a[valid]-rng.uniform(.1,12,len(t))
    x,v=advance(H[valid],-d[valid],A,B,t)
    assert (x<0).all()
    # Positive and negative tests for the threshold on reachable displacement.
    X=rng.uniform(1200,3800,len(H))
    boundary=cap_for_range(H,d,s,X)
    assert (impact(H,d,boundary-.05)*speed_limit(H,s)<X).all()
    assert (impact(H,d,boundary+.05)*speed_limit(H,s)>X).all()
    # Independently integrate polynomial kinematics at Gauss nodes.
    u1,u2=.5-.5/np.sqrt(3),.5+.5/np.sqrt(3)
    vel=lambda u:-d[valid]+t*(A*u+(B-A)*u*u/2)
    assert abs(H[valid]+t*(vel(u1)+vel(u2))/2-x).max()<1e-9
    assert abs(H[valid]+t*(vel(u1)+vel(u2)[::-1])/2-x).max()>1
    return dict(threshold=len(H),finite=int(valid.sum()))

def witness(H,vel,acc):
    # Piecewise affine net acceleration. Initial force tilt rotates toward vertical
    # at the knots, while retaining a declining along-track component.
    u=np.r_[vel[:2]/norm(vel[:2]),0.]
    r=np.array([u[1],-u[0],0.])
    angle=np.arctan2(acc@r,acc[2]+g)
    raw=np.r_[0.,0.,H];x=raw;v=vel;a=acc
    knots=[(0.,*x,*v,*a)]
    time=0.
    power=[];loads=[];jerks=[]
    def advance_to(b,T):
        nonlocal x,v,a,time
        assert T>0
        # Exact cubic specific energy derivative in normalized segment time.
        p=sum(Polynomial([vi,T*ai,T*(bi-ai)/2])*Polynomial([ai+gi,bi-ai])
              for vi,ai,bi,gi in zip(v,a,b,up*g))
        roots=p.deriv().roots()
        samples=[0.,1.]+[float(z.real) for z in roots if abs(z.imag)<1e-10 and 0<z.real<1]
        power.append(float(max(p(t) for t in samples)))
        loads.extend([norm(y+up*g)/g for y in [a,b]])
        jerks.append(norm(b-a)/T)
        x,v=advance(x,v,a,b,T)
        time+=T;a=b
        knots.append((time,*x,*v,*a))
    for f in np.arange(1,9)/8:
        along=(1-f)*(acc@u)-4*f
        transverse=np.sqrt((2.48*g)**2-along**2)
        tilt=(1-f)*angle
        new=u*along+r*transverse*np.sin(tilt)+up*(transverse*np.cos(tilt)-g)
        advance_to(new,1.8/8)
    advance_to(a,(-.2-v[2])/a[2]-.5)
    advance_to(-4*u,1.)
    assert abs(v[2]+.2)<1e-7
    advance_to(a,7.)
    check=dict(t=time,distance=norm(x[:2]),height=x[2])
    advance_to(-4*u-2*up,1.5)
    advance_to(a,float(impact(x[2],-v[2],a[2])))
    assert abs(x[2])<1e-8 and max(power)<0 and max(loads)<2.5
    K=np.array(knots)
    assert check['height']>10 and check['distance']>3000
    # Independent adaptive ODE solution, and a floor 10 m above datum.
    accfn=lambda t:np.array([np.interp(t,K[:,0],c) for c in K[:,7:10].T])
    def field(t,y):return np.r_[y[3:],accfn(t)]
    def floor(t,y):return y[2]-10
    ode=solve_ivp(field,[0,time],np.r_[raw,vel],rtol=1e-11,atol=1e-11,max_step=.03,events=floor)
    err=norm(ode.y[:3,-1]-x)
    assert err<.0005
    dist=norm(ode.y_events[0][0,:2])
    assert dist>3000
    return K,dict(check=check,specific_g=max(loads),jerk=max(jerks),max_power=max(power),
        time_s=time,distance_m=norm(x[:2]),impact_xy=x[:2].tolist(),floor10_m=dist,ode_error_m=err,turn_tilt_deg=np.rad2deg(angle))


def write(tag,data):
    with open(tag+'.csv','w') as f:
        w=csv.DictWriter(f,fieldnames=data[0].keys(),lineterminator='\n')
        w.writeheader()
        for r in data:w.writerow({k:('%.8f'%v if np.isfinite(v) else 'unbounded') if isinstance(v,float) else v for k,v in r.items()})
def study():
    answers={};terms=[];limits=[];phase=[]
    ref=dict(np.loadtxt('clock.csv',delimiter=',',skiprows=1))
    with zipfile.ZipFile('boeing.zip') as z:
        for k in (4,10):
            path=np.loadtxt(z.open('Case %02d.csv'%k),delimiter=',',skiprows=1)
            p=path[:,1:]*[1852,1852,.3048]
            assert np.array_equal(path[:,0],np.arange(len(path)))
            H=p[-1,2]
            tail=None
            for w in [1,2,4,8]:
                secant=(p[-1]-p[-1-w])/w
                _,v,a=np.polynomial.polynomial.polyfit(np.arange(-max(w,2),1),p[-max(w,2)-1:],2)
                a*=2
                if w==2:
                    v=(3*p[-1]-4*p[-2]+p[-3])/2
                    a=p[-1]-2*p[-2]+p[-3]
                t=state(v,a)
                terms.append(dict(case=k,window=w,secant_horizontal=norm(secant[:2]),secant_down=-secant[2],secant_heading=az(secant),quadratic_window=max(2,w),**t))
                if w!=2:continue
                d=-v[2];s=norm(v)
                answers[k]=dict(height=H,**t,arrest_g=d*d/(2*g*H),ballistic_range=norm(v[:2])*float(impact(H,d,-g)),
                    unchanged_range=norm(v[:2])*H/d,
                    measured_constant_a_range=norm(v[:2]*impact(H,d,a[2])+a[:2]*impact(H,d,a[2])**2/2),
                    critical_angle_deg=np.degrees(np.arcsin(np.sqrt(2*1.5*g*H)/s)))
                if k==4:
                    K,W=witness(H,v,a)
                    answers[k]['example']=W
                    tail=np.array(W['impact_xy'])
                    np.savetxt('witness.csv',K,delimiter=',',fmt='%.11f',header='time_s,x,y,h,vx,vy,vz,ax,ay,az',comments='')
                for angle in (-5,-2,-1,-.5,0,.5,1,2,5):
                    for sf,hf in [(1.,0.),(.98,15.),(1.02,-15.)]:
                        ss=s*sf;dd=ss*np.sin(np.deg2rad(t['dive']+angle));hh=H+hf
                        r=dict(case=k,angle_change=angle,speed_factor=sf,height_change=hf,down=dd,
                          arrest_g=dd**2/(2*g*hh),allow2_g=float(cap_for_range(hh,dd,ss,2000))/g,
                          allow3_g=float(cap_for_range(hh,dd,ss,3000))/g)
                        for cap in [0,.5,1,1.5,2,3,5,10]:
                            r['up_%sg_m'%cap]=float(impact(hh,dd,cap*g))*speed_limit(hh,ss)
                        limits.append(r)
                dlow=.98*s*np.sin(np.deg2rad(t['dive']-5))
                high=H+15
                if k==10:
                    answers[k]['uniform_5g_m']=float(impact(high,dlow,5*g)*speed_limit(high,1.02*s))
            # Under linear interpolation, extrema of chord norm occur at
            # endpoints or projections onto each chart segment.
            times=np.unique(np.r_[ref[k]-60,np.arange(np.ceil(ref[k]-60),np.floor(ref[k]+60)+1),ref[k]+60])
            c=p[-1,:2]-np.stack([np.interp(times,path[:,0],x) for x in p[:,:2].T],1)
            d=np.diff(c,axis=0)
            w=np.clip(-(d*c[:-1]).sum(1)/(d*d).sum(1),0,1)
            maximum=norm(c,axis=1).max()
            answers[k]['phase_min_m']=norm(c[:-1]+w[:,None]*d,axis=1).min()
            answers[k]['phase_max_m']=maximum
            answers[k]['phase_rot_1deg_max_m']=2*maximum*np.sin(np.deg2rad(.5))
            for off in [-60,-30,0,30,45,48,52,57,60]:
                q=ref[k]+off
                chord=p[-1,:2]-np.array([np.interp(q,path[:,0],x) for x in p[:,:2].T])
                row=dict(case=k,offset_s=off,chord_m=norm(chord),azimuth=az(chord))
                for delta in [.5,1,2,5,10]:
                    row['rot_%sdeg_m'%delta]=2*norm(chord)*np.sin(np.deg2rad(delta/2))
                row.update(example_impact_chord_m=norm(chord+tail) if k==4 else '',
                         example_impact_azimuth=az(chord+tail) if k==4 else '')
                phase.append(row)
    write('terminal',terms);write('limits',limits);write('phase',phase)
    with open('results.json','w') as f:json.dump(answers,f,indent=2);f.write('\n')
    print(answers[4]['example'])
if __name__=='__main__':
    print(controls())
    study()
