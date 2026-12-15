from solve import *
from scipy.optimize import least_squares
from controls import accepted
import earlier,holdout,verify

with open('witness.csv') as f:
    BASE=next(row for row in csv.DictReader(f) if row['site']=='SE')
ORIGIN=tuple(float(BASE[k]) for k in ('first_lon','first_lat'))
HOLD=float(BASE['hold_s'])
END=SITES['SE']
Q=Model(**json.loads(Path('parameters.json').read_text()))


def delta(a,b):
    az,_,dist=GEO.inv(*a,*b)
    return np.array([dist*m.sin(az*D),dist*m.cos(az*D)])


def forward(r,step=.25):
    ts=np.linspace(0,r.t[-1],int(r.t[-1]/step)+2)
    h,v,chi,e,n,_=r.sol(ts)
    return walk(*ORIGIN,e,n,h)


def single(t,step=2):
    def loss(angle):
        return simulate(replace(Q,glide=angle),HOLD,step).t[-1]-t
    return replace(Q,glide=brentq(loss,5.6,6.,xtol=1e-8)),HOLD


def fixed(t,x0,bounds,keys=('glide','hold','recovery'),step=3):
    def unpack(theta):
        spec=dict(zip(keys,theta))
        h=spec.pop('hold',HOLD)
        return replace(Q,**spec),h
    def loss(theta):
        q,h=unpack(theta)
        r=simulate(q,h,step)
        return np.r_[r.t[-1]-t,delta(END,forward(r,.5))/100]
    opt=least_squares(loss,x0,bounds=bounds,x_scale='jac',diff_step=5e-5,ftol=1e-8,xtol=1e-8,max_nfev=50)
    return opt,unpack(opt.x)


def centered(t):
    def fun(x):
        q=replace(Q,glide=x[0])
        r=simulate(q,x[1],2)
        return [r.t[-1]-t,residual(q,END,r)[-1]]
    out=least_squares(fun,[5.76,.8],bounds=([5.6,0],[6,10]),diff_step=5e-5,xtol=1e-9)
    return replace(Q,glide=out.x[0]),out.x[1]


def attempt(spec):
    t,keys,x0,bounds=spec
    opt,(q,h)=fixed(t,x0,bounds,keys)
    s,r,d=summarize(q,'SE',h)
    return dict(free=' '.join(keys),target=t,angle=q.glide,recovery=q.recovery,hold=h,
                roll=q.roll,turn=q.turn,transition=q.transition,h=q.h,time=r.t[-1],
                miss_fixed_m=np.linalg.norm(delta(END,forward(r))),load=s['max_n'],
                max_roll=s['max_roll_deg_s'],KCAS=s['max_KCAS'],cost=opt.cost)


def audit(label,t,q,h):
    s,r,d=summarize(q,'SE',h)
    a=(s['first_lon'],s['first_lat'])
    z=earlier.prior(q,label,END,a)
    arr=export(q,'SE',r,d,h)
    dest=Path('path_'+label+'.csv')
    Path('path_SE.csv').replace(dest)
    verify.check(label)
    if label not in ('501','fixed_xy'):
        dest.unlink()
    sinks=d[np.searchsorted(d[:,0],[0.,DELTA]),6]
    sink_err=max(abs(sinks-np.array(q.sinks())/FPM))
    alt=simulate(q,h,.5)
    step_error=abs(alt.t[-1]-r.t[-1])
    alt_start=follow(*END,alt,step=.1)[0]
    geo_error=np.linalg.norm(delta(a,alt_start))
    displacement=np.linalg.norm(delta(ORIGIN,a))
    miss=np.linalg.norm(delta(END,forward(r)))
    flags=[s['screen'],abs(z['t0011'])<29,abs(z['f0011'])<7,arr[:,11].max()<.85,
           arr[:,12].max()<330,arr[:,9].min()>.1,arr[:,9].max()<2,arr[:,10].max()<1.2,
           sink_err<.1,step_error<.01,geo_error<2,abs(r.t[-1]-t)<.01,
           np.max(np.abs(arr[:,7]))<=45,np.max(abs(np.diff(arr[:,7])/np.diff(arr[:,0])))<6]
    if not all(flags):
        raise ValueError((label,flags))
    if label=='fixed_xy' and not accepted(r.t[-1]-t,miss):
        raise ValueError('fixed coordinates')
    fitrow=earlier.evaluate(z,'constant')
    call=holdout.test(fitrow)
    print(label,q.glide,r.t[-1],displacement,miss,s['weighted_z'],fitrow['t_rms'],call['mean_residual_Hz'],flush=True)
    return dict(label=label,target=t,glide=q.glide,h=q.h,hold=h,time=r.t[-1],start_shift_m=displacement,
        original_xy_miss_m=miss,previous_h=z['h'],previous_kt=z['kt'],previous_time_err=z['t0011'],
        previous_frequency_err=z['f0011'],sink1=sinks[0],sink2=sinks[1],
        max_sink_err=sink_err,step_time_error=step_error,step_position_error=geo_error,
        max_path_M=max(arr[:,11]),max_path_KCAS=max(arr[:,12]),min_path_load=min(arr[:,9]),
        max_path_load=max(arr[:,9]),max_path_CL=max(arr[:,10]),early_course=fitrow['course'],
        early_kt=fitrow['early_kt'],early_timing_rms=fitrow['t_rms'],early_timing_max=fitrow['t_max'],
        early_frequency_rms=fitrow['f_rms'],early_frequency_max=fitrow['f_max'],call_err=call['mean_residual_Hz'],
        **s)


def run():
    from concurrent.futures import ProcessPoolExecutor
    if not all(row['passed'] for row in json.loads(Path('controls.json').read_text())):
        raise ValueError('synthetic gates')
    variants=[
      (501,('glide','hold','recovery'),[5.75,1.5,25],([4.7,.001,10],[6.8,15,45])),
      (501,('glide','hold','recovery','roll','turn','transition'),[5.9,2,12,10,28,1],([4.7,.001,10,7,15,.05],[6.8,25,45,25,45,4])),
      (501,('glide','hold','recovery','roll','turn','transition'),[5.75,4,22,15,20,2],([4.7,.001,10,7,15,.05],[6.8,25,45,25,45,4]))]
    with ProcessPoolExecutor(3) as pool:
        futures=[pool.submit(attempt,z) for z in variants]
        rows=[audit('baseline',float(BASE['t_impact_s']),Q,HOLD)]
        for t in [500,501,502]:
            rows.append(audit(str(t),t,*single(t)))
        rows.append(audit('centered',501,*centered(501)))
        opt,solution=fixed(501,[5.8,1.5,10300],([5.,.001,9000],[7.,10,11500]),('glide','hold','h'))
        rows.append(audit('fixed_xy',501,*solution))
        csvout('refits.csv',rows)
        csvout('fixed_attempts.csv',[f.result() for f in futures])
    q,h=single(501)
    stress=[]
    for a in [-.05,-.01,0,.01,.05]:
        r=simulate(replace(q,glide=q.glide+a),h,1)
        x=follow(*END,r)[0]
        stress.append(dict(angle_shift=a,time=r.t[-1],shift_to_reach_SE_m=np.linalg.norm(delta(
            (rows[2]['first_lon'],rows[2]['first_lat']),x))))
    csvout('perturb.csv',stress)
    with open('clock.csv') as f:
        delays=[float(r['emission_delay_fill_s']) for r in csv.DictReader(f) if r['site']=='SE' and float(r['delta'])<=10]
    print('ocean models',len(delays),min(delays),max(delays),'residual range at 501 s',501-max(delays),501-min(delays))


if __name__=='__main__':
    run()
