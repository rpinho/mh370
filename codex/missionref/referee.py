"""No imports from mission.py. Independent event occupancy, route and acceleration tests."""
import numpy as np,csv,datetime as dt
from pyproj import Geod
from scipy.optimize import brentq
def read(f):
    with open(f) as h:return list(csv.DictReader(h))
d=np.load('fixes.npz');p=d['xy'];t=d['times']
times=[dt.datetime.fromtimestamp(float(a),dt.timezone.utc).strftime('%d %H:%M') for a in t]
sites={r['site']:(float(r['lon']),float(r['lat'])) for r in read('sites.csv')}
def dist(x,y):return g.inv(*x,*y)[2]/1852
def along(i,nm):return g.fwd(*p[i],g.inv(*p[i],*p[i+1])[0],nm*1852)[:2]
def minute(stamp):
    day,h=stamp.split(' ');hh,mm=map(int,h.split(':'))
    return (int(day)-6)*1440+hh*60+mm
def verify_event(time,nm,m,limit):
    i=(int(time)-1)//30
    # Discretize into 60 separate 1-minute capacity constraints.
    budget=[3 if time-m<=j<time else limit for j in range((i-1)*30,(i+1)*30)]
    n=int(time-i*30)
    def check(u,v,b):
        if v>0: assert u<=v+1e-8
        else: assert u<1e-8
    if limit==0:
        assert abs(nm-D[i]*n/30)<1e-8
        assert all(D[j//30]*2<=3 for j in range(time-m,time))
    else:
        check(D[i-1],sum(budget[:30])/60,'prev')
        check(nm,sum(budget[30:30+n])/60,'start')
        check(D[i]-nm,sum(budget[30+n:])/60,'end')
    assert -1e-8<=nm<=D[i]+1e-8
    return along(i,nm)
def verify_all(name):
    count=0
    for r in read('paired.csv'):
        if r['earth']!=name or r['kind']!='witness' or not r['launch']:continue
        start,end=minute(r['launch']),minute(r['pickup']);m=int(r['slow_min']);lim=float(r['cap'] or 0)
        assert 900<=end-start<=60*int(r['life_h'])
        l=verify_event(start,float(r['launch_nm_from_fix']),m,lim)
        h=verify_event(end,float(r['pickup_nm_from_fix']),m,lim)
        a,b=sites['A'],sites['12062']
        if r['first']!='A':a,b=b,a
        slack=((end-start-900)*3.665/60-dist(l,a)-dist(a,b)-dist(b,h))*1.852
        assert abs(slack-float(r['max_slack_km']))<1e-6
        count+=1
    return count

def precise(name):
    # The 20-minute bound in paired.csv forces pickup during the 17:30→18:00 interval.
    checks=[r for r in read('paired.csv') if r['earth']==name and r['cap']=='12.2' and r['kind']=='bound'
           and r['slow_min']=='20' and r['life_h']=='65']
    assert [(r['earliest'],r['latest']) for r in checks]==[('13 17:39','13 17:41')]
    def quota(u):return (30*u-60*D[-2:])/(u-3) # maximum minutes spent at ≤3 in each half-hour
    crit=brentq(lambda u:sum(quota(u))-20,10,12.2)
    start=minute('11 01:05')
    l=verify_event(start,.25,20,crit)
    assert times[-2]=='13 17:30'
    a=sites['12062'];b=sites['A']
    def route(x):
        h=along(-2,3*x/60)
        return 1.852*((minute('13 17:30')+x-start-900)*3.665/60-dist(l,a)-dist(a,b)-dist(b,h))
    # Event and pre-event intervals have constant slow speed of 3. Other periods
    # use their uniquely determined lower-than-cap speed. Test all continuous extremes.
    rows=[]
    for u in [crit,12.2]:
        low,high=20-quota(u)[0],quota(u)[1]
        assert low<=high+1e-9
        for x in [low,high]:
            fast=(D[-2:]*60-3*np.array([20-x,x]))/np.array([10+x,30-x])
            assert np.max(fast)<=u+1e-9 and np.min(fast)>3
            assert route(x)>4
        # Monotone by triangle inequality: transit gains 3.665 kt as endpoint moves ≤3.
        rows.append([name,u,low*60,high*60,route(low),route(high),sum(quota(u))])
    # Necessary peak acceleration. Even at most favorable split, with acceleration
    # limited, demand may exceed maximum possible speed integral in the hour.
    # Each fast part has at least 19 minutes. Distance in knot-minutes.
    u=12.2;space=(u-3)*(sum(quota(u))-20)
    r=(u-3)**2/space # knots/minute
    assert (u-3)/r<19 and min(10+low,30-high)>19
    assert abs((u*40+3*20-(u-3)**2/r)-60*sum(D[-2:]))<1e-9
    return rows,r*(1852/3600)/60

for name,g in [('WGS84',Geod(ellps='WGS84')),('sphere',Geod(a=6371008.8,f=0))]:
    D=np.array([dist(a,b) for a,b in zip(p,p[1:])])
    print(name,verify_all(name),'witness maxima independently checked')
    rows,r=precise(name)
    print('cap, opening and closing seconds past 17:30, spare km at both ends, max allowed slow minutes')
    for x in rows:print(' '.join(str(round(float(v),6)) for v in x[1:]))
    print('necessary minimum peak speed change rate (m/s^2)',round(r,6))

# Independent southern stress test: permit no search overhead and bound the
# launch AND pickup distances separately, preserving elapsed-time coupling.
g=Geod(ellps="WGS84")
rows=read("mapped.csv")
pts=np.array([(float(z["lon"]),float(z["lat"])) for z in rows])
# Cross-check geodesics against a sphere using a separate haversine formula.
def hav(x,y):
    x,y=np.deg2rad(x),np.deg2rad(y)
    a=np.sin((x[...,1]-y[...,1])/2)**2+np.cos(x[...,1])*np.cos(y[...,1])*np.sin((x[...,0]-y[...,0])/2)**2
    return 6371008.8/1852*2*np.arcsin(np.sqrt(a))
model=Geod(a=6371008.8,f=0)
for q in pts[::4]:
    assert np.max(abs(model.inv(*np.repeat([q],len(p),axis=0).T,*p.T)[2]/1852-hav(q,p)))<1e-8
floors=[]
for q in pts:
    km=g.inv(*np.repeat([q],len(p),axis=0).T,*p.T)[2]/1000
    floors.append(np.maximum(0,(km[:-1]+km[1:]-25)/2))
floors=np.array(floors)
assert floors.shape==(399,372)
assert abs(floors.min()-261.18696)<1e-5
for life,overhead in [(65,9),(76,9),(76,0)]:
    best=(np.inf,None,None)
    for gap in range(2*overhead,2*life+1):
        hours=min((gap+1)/2,life)-overhead
        s=floors[:,0:372-gap]+floors[:,gap:]
        assert s.shape==(399,372-gap)
        if s.min()/hours<best[0]:
            i,j=np.unravel_index(np.argmin(s),s.shape)
            best=(s.min()/hours,i,(times[j],times[j+gap]))
    print('southern minimum necessary kt, life',life,'overhead',overhead,round(best[0]/1.852,6),'contact',rows[best[1]]['i'],'interval starts',*best[2])
    assert best[0]/1.852>3.665
