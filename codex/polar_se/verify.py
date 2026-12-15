from family import *
from concurrent.futures import ProcessPoolExecutor

def independent(x,end):
    before,old,fn,diff,time,bk=setup()
    warm=max(0.,end-baseend)
    def scale(t,l,r):
        if t<=l:return 0.,0.
        if t>=r:return 1.,0.
        z=(t-l)/(r-l)
        return 3*z*z-2*z*z*z,6*z*(1.-z)/(r-l)
    def ang(t):
        if t<C:
            a,b,ph=old(t)
            s,q=scale(t,-120.,-108.);y,z=scale(t,-20.,0.)
            return a+d*x[0]*(s-y),b+d*x[0]*(q-z),ph
        w,dw=scale(t,50.,450.+warm)
        r=t-warm*w
        dr=1-warm*dw
        if r>=470.:
            a,b,bank=.05,0.,0.
        else:
            k=min(1.,(r-C)/36.)
            tt=r-.075*(r-C)*(1-k)**2
            a=float(fn(tt))
            b=float(diff(tt))*(1.-.075*(1-k)*(1.-3*k))*dr
            bank=np.interp(r,time,bk)*(1.-scale(r,460,470)[0])
        w,dw=scale(t,end-19,end)
        a+=6.95*w;b+=6.95*dw
        for j,(l,m,h) in enumerate([(12,45,150),(45,150,280),(150,280,380),(280,380,435),(380,435,460)]):
            if l<=r<=h:
                u,du=scale(r,l,m);v,dv=scale(r,m,h)
                a+=x[j+1]*(u-v);b+=x[j+1]*dr*(du-dv)
        bank+=x[-1]*(scale(t,18,31)[0]-scale(t,31,58)[0])
        return a*d,b*d,bank*d
    return ang
def readfits():
    return json.load(open('fit_r1.json'))+json.load(open('extension.json'))
def newchecks(rows):
    gates()
    rng=np.random.default_rng(260)
    err=0.
    for row in rows:
        t=np.r_[rng.uniform(-120.,row['end']+10,1024),-120.,0.,T,C,row['end']]
        x=np.array(row['x']);fun=independent(x,row['end'])
        err=max(err,np.max(abs(shapes(t,row['end'])@np.r_[1.,x]-np.array([fun(i) for i in t]))))
    print('dual controls difference',err,flush=True)
    assert err<1e-10
def verify_one(spec):
    row,prod,engine=spec
    name='steeptime2';mode='early'
    second,before,_,_=base(name)
    deadline=row['end'];xpar=np.array(row['x'])
    profile=independent(xpar,deadline)
    if 'replace' in row:
        smooth=profile
        original=base(name)[2]
        def profile(t):
            old=original(t)
            new=smooth(t)
            if row['replace']=='original':return old
            if row['replace']=='original_late':return old if t>=470 else (new[0],new[1],old[2]) if t>460 else new
            if row['replace']=='recovery_only':return (new[0],new[1],old[2]) if t<=C+36 else old
            if row['replace']=='terminal_only':return old if t<=C+36 else new
            return new
    # Confirm continuous connection to the prescribed ground vector at power loss.
    assert abs(profile(-120)[0])<1.e-10
    start=-120 if mode=='early' else T
    seed=before if mode=='early' else second
    h0,v0,chi0,x0,y0,_=seed
    x0/=d;y0/=d
    a0=profile(start)[0];hv=v0*math.cos(a0)
    E=hv*math.sin(chi0);N=hv*math.cos(chi0);down=v0*math.sin(a0)
    static=mode in ('advection','calm')
    isa=mode in ('wind','calm','advection')
    at=met(prod)
    calm=mode=='calm'
    def wx(t,x,y,h):
        if calm:
            p,rho,s=air(h)
            return p,p/(R*rho),0.,0.
        return at(t,x,y,h)
    u0,w0=wx(start,x0,y0,h0)[2:]
    dv=0.;da=0.
    if mode in ('ground','early'):
        speed=math.hypot(E-u0,N-w0)
        v0=math.hypot(down,speed)
        chi0=math.atan2(E-u0,N-w0)
        da=math.atan2(down,speed)-a0
    else:
        E+=u0;N+=w0;dv=math.hypot(u0,w0)
    def ctrl(t):
        a,b,c=profile(t)
        if da and t<start+10:
            x=(t-start)/10
            a+=da*(1-x)**2*(1+2*x)
            b-=da*.6*x*(1-x)
        return a,b,c
    def fun(t,y,details=False):
        h,x,lat,A,B=y
        a,da1,bank=ctrl(t);s,c=math.sin(a),math.cos(a)
        p,temp,u,w=wx(t,x,lat,h)
        if isa:
            p,rho,sound=air(h)
        else:
            rho=p/(R*temp)
            sound=math.sqrt(1.4*R*temp)
        if engine=='air':
            v=A;e=math.sin(B);n=math.cos(B)
            e1=v*c*e+u;n1=v*c*n+w
        else:
            e1=A;n1=B
            e=e1-u;n=n1-w
            speed=math.hypot(e,n)
            e/=speed;n/=speed;v=speed/c
        dz=-v*s
        dx,dy=geovel(x,lat,h,e1,n1)
        if static:
            du,dw=0.,0.
        elif engine=='air':
            du,dw=at(t,x,lat,h,(dx,dy,dz))
        else:
            eps=.0002
            ue,we=at(t+eps,x+dx*eps,lat+dy*eps,h+dz*eps)[2:]
            du,dw=(ue-u)/eps,(we-w)/eps
        head=du*e+dw*n
        side=du*n-dw*e
        L=(G*c-v*da1+head*s)/math.cos(bank)
        q=.5*v*v*rho*S/M
        cl=L/q
        drag=q*((1-row['mix'])*(.034+.051*cl*cl)+row['mix']*(.024+.047*cl*cl))
        if details:
            mach=v/sound
            qc=p*math.expm1(3.5*math.log1p(.2*mach*mach))
            cas=340.294*math.sqrt(5*math.expm1(2./7*math.log1p(qc/101325.)))*3600/1852.
            return v,e1,n1,-dz,cas,mach,L/G,cl,u,w
        if engine=='air':
            return dz,dx,dy,G*s-drag-head*c,(L*math.sin(bank)-side)/(v*c)
        fore=L*math.cos(bank)*s-drag*c
        sideways=L*math.sin(bank)
        return dz,dx,dy,fore*e+sideways*n,fore*n-sideways*e
    y0=[h0,x0,y0,v0,chi0] if engine=='air' else [h0,x0,y0,E,N]
    def water(t,y):return y[0]
    water.terminal=True
    assert engine=='air' or not static
    r=solve_ivp(fun,[start,deadline+140],y0,method='DOP853' if engine=='air' else 'RK45',
                events=water,dense_output=True,max_step=.5 if engine=='air' else .24,
                atol=1.e-9,rtol=2e-10)
    assert r.success and len(r.t_events[0])==1
    stop=r.t[-1];h,x,y,_,_=r.y[:,-1]
    knots=np.load(name+".npz")["t"]
    ts=np.unique(np.r_[np.arange(start,stop,.05),stop,T,knots[knots<=stop],np.nextafter(deadline,np.inf) if stop>deadline else stop])
    z=np.array([fun(t,v,True) for t,v in zip(ts,r.sol(ts).T)])
    v,e1,n1,sink1,cas,mach,load,cl,u,w=z.T
    az,_,dist=g.inv(*goal,x,y)
    bearing=g.inv(*origin,*goal)[1]+180.
    dt=stop-deadline
    obs=[]
    if mode=='early':
        for t,b0,f0 in [(0,18400,182),(T,18380,-2)]:
            z1=r.sol(t);ve,east,north,sd=fun(t,z1,True)[:4]
            angle=math.atan2(sd,math.hypot(east,north))
            alt,lon,lat=z1[:3]
            vel=math.sqrt(sd*sd+east*east+north*north)
            _,bt,hz=burst(t,np.array([alt,vel,math.atan2(east,north),lon*d,lat*d,0]),angle)
            obs.extend([alt,sd/FPM,bt-b0,hz-f0])
    else:obs=['']*8
    height501=r.sol(501)[0] if stop>501 else ''
    height_end=r.sol(deadline)[0] if stop>deadline else ''
    bto=np.array([obs[2],obs[6]])
    weights=1./np.square([63.,43.])
    score=max(abs(weights@bto)/np.sqrt(weights.sum()),abs(bto[0])/63,abs(bto[1])/43,abs(obs[3])/13,abs(obs[7])/13)
    bank=np.array([ctrl(t)[2] for t in ts])/d
    intervals=np.diff(ts)
    rollmax=max(abs(np.diff(bank)[intervals>1e-6]/intervals[intervals>1e-6]))
    passed=score<1 and max(load)<2 and min(load)>.1 and max(cas)<330 and max(mach)<.85 and max(cl)<1.2 and max(abs(bank))<45 and rollmax<6.
    row=dict(case=row['case'],status=row['status'],product=prod,engine=engine,start=start,target=deadline,hit=stop,dt=dt,
              h10=r.sol(stop-10.)[0],bankmax=max(abs(bank)),rollmax=rollmax,score=score,passes=passed,
              dt501=stop-501,lon=x,lat=y,miss_m=dist,east_m=dist*math.sin(d*az),north_m=dist*math.cos(d*az),
              along_m=dist*math.cos((az-bearing)*d),right_m=dist*math.sin((az-bearing)*d),height501=height501,hdeadline=height_end,
              speedjump=dv,gamma_shift=da/d,initial_v=v0,initial_u=u0,initial_w=w0,
              casmax=max(cas),machmax=max(mach),minload=min(load),maxload=max(load),maxcl=max(cl),sinkfinal=sink1[-1],
              **dict(zip(['h0','sink0','bto0','bfo0','h8','sink8','bto8','bfo8'],obs)))
    print(row['case'],prod,deadline,engine,'t',round(stop,3),'miss',round(dist,1),'along',round(row['along_m'],1),'right',round(row['right_m'],1),'maxload',round(max(load),4),flush=True)
    return row

if __name__=='__main__':
    rows=readfits()
    newchecks(rows)
    args=[(row,prod,eng) for row in rows for prod in ['R1','R2'] for eng in ['air','ground']]
    with ProcessPoolExecutor(5) as pool:
        results=list(pool.map(verify_one,args))
    write('check.csv',results)
