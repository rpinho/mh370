"""Frozen-track 23:14 call check using published Table 9 convention, no retuning."""
from earlier import *
tobs,obs=np.loadtxt('c6.csv',delimiter=',',skiprows=1).T
assert len(obs)==29 and min(obs)==216 and max(obs)==222 and round(obs.mean())==217
start=4*3600+14*60
def callfreq(t,x,y,h,course,kt,delta=0):
    s=ephem(t)
    sv=ephem(t,nu=1)
    pos=np.stack(XYZ.transform(x,y,h),axis=-1)
    ground=np.stack(XYZ.transform(x,y,np.zeros_like(h)),axis=-1)
    east=np.stack([-np.sin(x*D),np.cos(x*D),np.zeros_like(x)],axis=-1)
    north=np.cross(unit(pos-ground),east)
    v=(np.sin(course*D)[:,None]*east+np.cos(course*D)[:,None]*north)*kt[:,None]*K
    return 150-33+((1646652500+delta)*(dot(unit(s-pos),v-sv)-dot(unit(ideal-ground),v))
                 -(3615152500+delta)*dot(unit(s-PERTH),sv))/299792458.
def test(row):
    tc=np.r_[start,start+tobs]
    lag=18659.928-tc
    t=np.unique(np.r_[np.arange(0.,lag[0],5),lag,900])
    course,late,early=[float(row[v]) for v in ('course','late_kt','early_kt')]
    def schedule(t):
        p=np.minimum(1,t/900.)
        smooth=p*p*(3-2*p)
        k=float(row['kt'])
        return 180+(course-180)*smooth,k+(late-k)*smooth+(early-late)*np.maximum(0,t-900)/(back[0]-900)
    a,v=schedule(.5*(t[:-1]+t[1:]))
    e=np.r_[0,-np.cumsum(v*K*np.diff(t)*np.sin(a*D))]
    n=np.r_[0,-np.cumsum(v*K*np.diff(t)*np.cos(a*D))]
    h=np.full_like(n,float(row['h']))
    x,y=walk(float(row['x']),float(row['y']),e,n,h,True)
    j=np.searchsorted(t,lag)
    args=tc,x[j],y[j],h[j],*schedule(lag)
    result=callfreq(*args)
    mean=result[1:].mean()
    err=mean-obs.mean()
    return dict(site=row['name'],mode=row['mode'],lon=x[j[0]],lat=y[j[0]],published_epoch_Hz=result[0],
                samples_mean_Hz=mean,mean_residual_Hz=err,minus5_Hz=err-5,plus5_Hz=err+5,
                carrier_plus_5MHz_effect_Hz=(callfreq(*args,delta=5e6)-result).mean(),
                expected_change_Hz=result[-1]-result[1],last_Hz=result[-1])
if __name__=='__main__':
    validation=callfreq(*[np.array([v]) for v in (start,93.,-26.6,10000,179,829/1.852)])[0]
    print('Reference replay',validation,'published',222,'observed',obs.mean(),'sd',obs.std(ddof=1))
    assert abs(validation-222)<1.
    with open('earlier.csv') as f:rows=[test(r) for r in csv.DictReader(f)]
    csvout('holdout.csv',rows)
    for mode in ['fixed','constant','trend']:
        group=[r for r in rows if r['mode']==mode]
        for k in ['samples_mean_Hz','mean_residual_Hz','carrier_plus_5MHz_effect_Hz']:
            vals=np.array([r[k] for r in group])
            print(mode,k,'sites',np.round(vals[:5],3),'control range',np.round([vals[5:].min(),vals[5:].max()],3))
