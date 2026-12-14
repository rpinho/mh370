from geometry import *
from numpy.polynomial import Polynomial
from scipy.integrate import solve_ivp
K=2.48*g
def unit(v):return v/norm(v)
def right(u):return np.array([u[1],-u[0],0.])
def power(v,a,b,T):
    # Specific energy rate is cubic along each constant-jerk segment.
    p=sum(Polynomial([vi,T*ai,T*(bi-ai)/2])*Polynomial([ai+gi,bi-ai])
              for vi,ai,bi,gi in zip(v,a,b,z*g))
    roots=p.deriv().roots()
    samples=[0.,1.]+[float(q.real) for q in roots if abs(q.imag)<1e-10 and 0<q.real<1]
    return max(p(t) for t in samples)
def seed(delta):
    H,v,a,sec=terminal()
    u=unit(v-v[2]*z);r=right(u)
    # Cubic perturbation of the final two seconds that leaves all three
    # recorded samples unchanged. Its second derivative is 3*(t+1)*dv.
    dv=delta*(r-z*(r@a)/(g+a[2]))
    assert max(norm(a+z*g+3*b*dv) for b in (-1,1))<K
    v2=v-2*a+dv
    assert power(v2,a-3*dv,a+3*dv,2)<0
    for t in (-2.,-1.,0.):
        q=2+t
        start=2*a-2*v
        end=start+q*v2+(a-3*dv)*q*q/2+.5*dv*q**3
        assert norm(end-(t*v+.5*t*t*a))<1e-8
    return H,v+dv,a+3*dv

def example(T,sgn,join=True,floor=0.,delta=0.,stop=99.):
    H,v,a=seed(delta)
    ref=terminal()[1]
    u=unit(v-v[2]*z);r=right(u)
    start=np.r_[0.,0.,H-floor]
    A=np.sqrt(K*K-4**2)-g
    if not join:a=-4*u+A*z
    x=start
    t=0.
    knots=[(t,*x,*v,*a)]
    max_power=-np.inf;load=0.;jerk=0.;vmin=1e9
    def step(b,dt):
        nonlocal x,v,a,t,max_power,load,jerk,vmin
        assert dt>0
        max_power=max(max_power,power(v,a,b,dt))
        load=max(load,norm(a+z*g)/g,norm(b+z*g)/g)
        jerk=max(jerk,norm(b-a)/dt)
        x=x+v*dt+(2*a+b)*dt*dt/6
        v=v+(a+b)*dt/2
        a=b;t+=dt
        assert v[2]<0 and x[2]>-1e-6
        vmin=min(vmin,norm(v[:2]))
        knots.append((t,*x,*v,*a))
    if join:
        theta=np.arctan2(a@r,a[2]+g);along=a@u
        for f in np.arange(1,9)/8:
            tilt=(1-f)*theta
            parallel=(1-f)*along-4*f
            b=parallel*u+np.sqrt(K**2-parallel**2)*(np.sin(tilt)*r+np.cos(tilt)*z)-g*z
            step(b,1.8/8)
    # Maintain upward acceleration A, taper to zero in one second and
    # cruise at a constant sink rate selected analytically to contact at T.
    h=x[2];w=-v[2]
    base=h-w*w/(2*A)-A/24;B=T-t-w/A
    assert B>0 and base>0,(T,sgn,floor,delta,base)
    sink=2*base/(B+np.sqrt(B*B+2*base/A))
    step(a,(w-sink)/A-.5)
    def bank():
        V=unit(v-z*v[2])
        return -2.5*V+sgn*21.6*right(V)*np.clip(stop-t,0.,1.)
    step(bank(),1.)
    n=int(np.ceil((T-t)/.15))
    dt=(T-t)/n
    for _ in range(n):step(bank(),dt)
    assert max_power<0 and load<=2.48+1e-10
    assert abs(x[2])<1e-5 and abs(t-T)<1e-5
    D=norm(x[:2])
    r0=right(unit(ref-z*ref[2]))
    return np.array(knots),dict(join=join,delta=delta,floor=floor,T=T,turn=sgn,stop=stop,sink=sink,
          distance=D,lateral=x@r0,bearing=turn(x,ref),heading=turn(v,ref),
          max_specific_g=load,max_energy_rate=max_power,jerk=jerk,min_speed_xy_nodes=vmin)

def verify(K):
    # Independent adaptive integration of the same affine acceleration inputs.
    def ode(t,y):
        a=np.array([np.interp(t,K[:,0],c) for c in K[:,7:10].T])
        return np.r_[y[3:],a]
    exact=K[-1,1:7]
    num=solve_ivp(ode,[0,K[-1,0]],K[0,1:7],rtol=1e-10,atol=1e-10,max_step=.04)
    err=norm(num.y[:,-1]-exact)
    assert err<.005
    print('independent state error',err)

def main():
    import csv
    lookup={(r['model'],int(r['horizon'])):r for r in csv.DictReader(open('outer.csv')) if abs(float(r['cap_g'])-2.48)<1e-6}
    rows=[];samples=[]
    for join,floor,delta in [(True,0.,0.),(False,0.,0.),(True,10.,0.),(True,0.,-.6),(True,0.,.6)]:
        for T in [10,12,16,20,30,60]:
            for sgn in [-1,0,1]:
                k,r=example(T,sgn,join,floor,delta)
                tag='nominal' if delta==0. and floor==0 else 'secant'
                bounds=lookup[tag,T]
                for key,out in [('distance','max_distance'),('heading','heading_deg'),('bearing','bearing_deg'),('lateral','max_abs_lateral')]:
                    assert abs(r[key])<=float(bounds[out])+1e-6
                if T in (16,30) and join and not delta and not floor:
                    verify(k)
                    for row in k:
                        samples.append(dict(T=T,turn=sgn,**dict(zip('time x y h vx vy vz ax ay az'.split(),row))))
                rows.append(r)
    release=[]
    # Longer flight with an earlier end to the bank. Force tapers toward
    # straight deceleration during the last second before the stated cutoff.
    for stop in [20.,28.,36.,42.,48.,54.]:
        for sign in [-1,1]:
            k,r=example(60,sign,stop=stop)
            if stop==42.:verify(k)
            release.append(r)
    save('release',release)
    save('examples',rows)
    save('knots',samples)
if __name__=='__main__':main()
