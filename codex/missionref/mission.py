"""Private conditional reachability test, distances in nm, times in minutes."""
import numpy as np, csv, datetime as dt
from pyproj import Geod
from pathlib import Path

def load(f):
    with open(f) as h:return list(csv.DictReader(h))
def xy(rows):return np.array([[float(r['lon']),float(r['lat'])] for r in rows])
def write(f,rows):
    with open(f,'w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader();w.writerows(rows)

V=3.665/60
def distance(g,a,b):
    a,b=np.broadcast_arrays(a,b)
    return g.inv(*np.moveaxis(a,-1,0),*np.moveaxis(b,-1,0))[2]/1852
def bounds(u,m,t,delta=0):
    # Any event in [t-delta,t] after a fix with slow handling for m ending there.
    before=(u*t-(u-3)*np.minimum(m,t))/60
    after=u*(30-t+delta)/60
    prior=(30*u-(u-3)*np.maximum(0,m-t))/60
    current=(30*u-(u-3)*np.minimum(m,t-delta))/60
    return before,after,prior,current

def inject():
    r=np.random.default_rng(172325); n=8192
    t=r.uniform(.01,30,n);m=r.uniform(0,30,n);u=r.uniform(9.1,19,n)
    # Independent time integration on two half-hours including crossover.
    cut=np.sort(np.stack([-30+0*t,0*t,t-m,t,30+0*t]),axis=0)
    mid=(cut[1:]+cut[:-1])/2
    rate=np.where((mid>t-m)&(mid<t),3,u)
    legs=rate*np.diff(cut,axis=0)/60
    exact=np.stack([(legs*((mid>0)&(mid<t))).sum(axis=0),(legs*(mid>t)).sum(axis=0),
                    (legs*(mid<0)).sum(axis=0),(legs*(mid>0)).sum(axis=0)])
    a=np.array(bounds(u,m,t)); assert np.abs(a-exact).max()<1e-11
    cell=np.array(bounds(u,m,np.ceil(t),1));assert np.min(cell-exact)>-1e-10
    assert (abs(a[:,r.permutation(n)]-exact).max(axis=0)<1e-10).sum()<8
    # Known admissible split speeds, and impossibility after artificial extension.
    h1,h2,h3,h4=a
    x=h1*r.random(n);y=h2*r.random(n)
    assert ((x+y<=h4+1e-10)&(x<=h1)&(y<=h2)).all()
    assert np.all(h4+.01>h1+h2)
    # A change in launch by less than a minute can never cost a valid duration row.
    z=r.uniform(900,3900,n);j=np.ceil(t+z)-np.ceil(t)
    assert ((j<=3900)&(j>=900)&(j+1>=z)).all()
    print('8192 injections, grid bounds and artificial extensions passed. Max budget error',abs(a-exact).max())

def event(g,p,s,elapsed,u,m,model,outer):
    # elapsed relative to final observed fix. Endpoint belongs to preceding interval.
    k=len(p)-1+(elapsed-1)//30
    t=elapsed%30;t=np.where(t,t,30)
    assert k.min()>=1 and k.max()<len(p)-1
    azi,_,length=g.inv(*p[:-1].T,*p[1:].T);length=length/1852
    assert 2*length.max()<u
    l=length[k]; prior=length[k-1]
    # For first pickup at -210 only test the point, not the preceding minute.
    delta=np.where(elapsed==-210,0.,1.) if outer and len(elapsed)==211 else int(outer)
    if model=='linear':
        ok=(m==0)|((2*l<=3)&((t>=m)|(2*prior<=3)))
        a=l*t/30;b=a
    else:
        x,y,z,w=bounds(u,m,t,delta)
        ok=(prior<=z+1e-11)&(l<=w+1e-11)
        a=np.maximum(l-y,0);b=np.minimum(l,x)
        assert np.all(a[ok]<=b[ok]+1e-9)
    def at(v):
        return np.array(g.fwd(*p[k].T,azi[k],v*1852)[:2]).T
    if outer and model!='linear':
        # Valid for arbitrary detours, because endpoint distances constrain any route.
        d=np.maximum(0,np.maximum(distance(g,p[k,None],s)-x[:,None],
                                  distance(g,p[k+1,None],s)-y[:,None]))
        pick=None
    else:
        test=np.stack([at(a),at(b),at((a+b)/2)])
        ds=distance(g,test[:,:,None],s)
        d=ds.min(axis=0)
        pick=np.take_along_axis(np.broadcast_to(np.array([a,b,(a+b)/2])[:,:,None],ds.shape),
                                ds.argmin(axis=0)[None],axis=0)[0]
        if outer:d=np.maximum(0,d-(delta*l/30)[:,None])
    d[~ok]=np.inf
    return d,pick

def stamp(minute):
    return dt.datetime.fromtimestamp(float(epoch+60*minute),dt.timezone.utc).strftime('%d %H:%M')
def solve(g,name,p,s,u,m,model):
    arrivals=np.arange(-210,1);launches=np.arange(-210-76*60,-899)
    pair=float(distance(g,*s)); report=[]
    for outer in [False,True]:
        dl,wl=event(g,p,s,launches,u,m,model,outer)
        dr,wr=event(g,p,s,arrivals,u,m,model,outer)
        for life in [60,65,76]:
            rows=[]
            for a in [0,1]:
                start=76*60-life*60
                # optimize (arrival-launch-900)*V - Dlaunch - pair - Dreturn
                fare=(dl[:,a]+V*launches)[start:].copy()
                if outer:fare[:]-=V # allow up to one minute additional transit
                idx=np.arange(len(arrivals))+start
                if outer: # cannot extend at maximum life; recompute saturated boundary separately
                    win=np.lib.stride_tricks.sliding_window_view(fare,life*60-900+1)[:,1:]
                    best=win.argmin(axis=1)+1+idx
                    use=(dl[idx,a]+V*launches[idx])<fare[best-start]
                    best[use]=idx[use]
                else:
                    win=np.lib.stride_tricks.sliding_window_view(fare,life*60-900+1)
                    best=win.argmin(axis=1)+idx
                slack=(np.minimum(life*60,arrivals-launches[best]+int(outer))-900)*V-dl[best,a]-pair-dr[:,1-a]
                rows.append((slack,best))
            slack=np.maximum(rows[0][0],rows[1][0])
            viable=np.flatnonzero(slack>=0)
            best=int(slack.argmax())
            a=int(rows[0][0][best]<rows[1][0][best]);i=rows[a][1][best]
            possible=np.isfinite(slack[best])
            report.append(dict(earth=name,model=model,cap=u if model!='linear' else '',slow_min=m,life_h=life,
                kind='bound' if outer else 'witness',earliest=stamp(arrivals[viable[0]]-int(outer and viable[0]>0)) if len(viable) else '',
                latest=stamp(arrivals[viable[-1]]) if len(viable) else '',
                max_slack_km=round(slack[best]*1.852,6) if possible else '',
                launch=stamp(launches[i]) if possible else '',pickup=stamp(arrivals[best]) if possible else '',
                first=('A','12062')[a] if possible else '',
                launch_nm_from_fix=round(wl[i,a],9) if possible and not outer else '',
                pickup_nm_from_fix=round(wr[best,1-a],9) if possible and not outer else ''))
    for x,y in zip(report[:3],report[3:]):
        if x['max_slack_km']!='':assert x['max_slack_km']<=y['max_slack_km']
    return report

def southern(g,name,p,rows):
    contacts=xy(rows)
    d=distance(g,p[:,None],contacts)
    assert d.shape==(373,399)
    reports=[]
    for cap in [10,12.2,17,50/1.852]:
        lb=np.maximum(0,(d[:-1]+d[1:]-cap/2)/2)
        for mode in ['left','right','recover']:
            ids=np.where([r['mode']==mode for r in rows])[0]
            assert len(ids)==133
            i,j=np.unravel_index(lb[:,ids].argmin(),lb[:,ids].shape);j=ids[j]
            low=lb[i,j]; reports.append(dict(earth=name,cap_kt=round(cap,6),mode=mode,
             closest_fix_km=round(d[:,ids].min()*1.852,5),floor_km=round(low*1.852,5),
             contact=rows[j]['i'],interval_start=stamp((i-len(p)+1)*30),
             min_life_h=round(9+2*low/3.665,5),
             within_76h=int(np.sum(9+2*lb[:,ids].min(axis=0)/3.665<=76))))
    return reports

if __name__=='__main__':
    inject()
    d=np.load('fixes.npz');p=d['xy'];epoch=d['times'][-1]
    assert np.all(np.diff(d['times'])==1800) and stamp(0)=='13 18:00'
    s=xy([next(r for r in load('sites.csv') if r['site']==a) for a in ['A','12062']])
    assert np.max(abs(xy(load('sample.csv'))-s[1]))<1e-10
    report=[];south=[]
    for name,g in [('WGS84',Geod(ellps='WGS84')),('sphere',Geod(a=6371008.8,f=0))]:
        for m in [0,5,10,15,20,25,30]:
            report.extend(solve(g,name,p,s,10,m,'linear'))
            for cap in [10,12.2,17]:
                report.extend(solve(g,name,p,s,cap,m,'variable'))
        south.extend(southern(g,name,p,load('mapped.csv')))
    write('paired.csv',report);write('southern.csv',south)
