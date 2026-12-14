from model import *
from itertools import product
from search import measure
from controls import independent
from scipy.optimize import brentq

def stress(values,delta):
    # Two disjoint alternating groups, strict nearest-foot interior.
    values=values.copy()
    values[302:306,2]+=.3048*delta*np.array([1,-1,1,-1])
    values[310:314,2]+=.3048*delta*np.array([-1,1,-1,1])
    assert np.array_equal(np.rint(values[:,2]/.3048),np.rint(base[:,2]/.3048))
    return values

def bump(t,A):
    # A smooth oscillation vanishing identically at integer times.
    a=2*PI*(t-303)
    b=PI*(t-303.5)/8
    return -A*np.sin(a)*np.cos(b)/(2*PI), -A*(np.cos(a)*np.cos(b)-np.sin(a)*np.sin(b)/16)
def test(row,t,delta=0.,A=0.):
    site=sites[row['site']]
    method=row['method']
    geo=row['geometry']
    mirror=int(row['mirror'])
    yaw=DEG*float(row['angle'])
    samples=stress(base,delta)
    time=t+np.array([0.,DT])
    h,rate=curve(samples,method,time)
    s,r=bump(time,A)
    h=h[:,2]+s
    up=rate[:,2]+r
    part=path(method,geo,time)
    # Re-evaluate horizontal metric, including any new altitude.
    if geo=='height':
        coord,dcoord=curve(recover(samples),method,time)
        point=coord[:,1]*DEG
        m,n=radii(point,h)
        _,turn=inv(recover(samples)[-1,:2],coord[:,0],coord[:,1])
        hor=DEG*(m*dcoord[:,1]+1j*n*dcoord[:,0]*np.cos(point))/turn
    else:
        hor=part[2]
    moved=place((part[0],h,hor,up),geo,site,yaw,mirror)
    hz=[]
    for j in (0,1):
        loc=tuple(v[j:j+1] for v in moved)
        sat=state(j,row['orbit'])
        rhs=independent(loc,sat)[0]
        assert abs(sum(radio(loc,sat)[:3])[0]-rhs)<1e-8
        hz.append(rhs)
    return hz[0]-hz[1],*hz,*up

def run():
    with open('sweep.csv') as f:
        rows=list(csv.DictReader(f))
    summary=[]
    for name,method,orbit,mirror in product(sites,METHODS,ORBITS,['0','1']):
        filt=[r for r in rows if r['mode']=='optimized' and (r['site'],r['method'],r['orbit'],r['mirror'])==(name,method,orbit,mirror)]
        geo={r['geometry']:float(r['drop']) for r in filt}
        head=dict(site=name,method=method,orbit=orbit,mirror=mirror)
        summary.append(dict(**head,**geo,spread=max(geo.values())-min(geo.values())))
    save('comparison.csv',summary)
    print('Max geometry spread optimized Hz',round(max(r['spread'] for r in summary),6))
    results=[]
    for row in rows:
        if row['mode']!='fixed' or row['method'] not in ['pchip','s1','cubic']:continue
        t=303.5
        data=dict(site=row['site'],orbit=row['orbit'],mirror=int(row['mirror']),method=row['method'],geometry=row['geometry'],yaw=float(row['angle']))
        for k,d,A in [('raw',0.,0.),('round',.49,0.),('smooth',0.,.6)]:
            if k=='smooth' and row['method']!='cubic':
                score=first=second=u=v=np.nan
            else:
                score,first,second,u,v=test(row,t,d,A)
            data[k+'_drop']=score
            data[k+'_1']=first
            data[k+'_2']=second
            data[k+'_vz1']=u
            data[k+'_vz2']=v
        assert abs(data['raw_drop']-float(row['drop']))<1e-7
        data['root_ft']=brentq(lambda d:test(row,t,d)[0]-132,0.,.49) if data['round_drop']>132 else np.nan
        results.append(data)
    save('witnesses.csv',results)
    for name in sites:
        group=[r for r in results if r['site']==name and r['method']=='pchip']
        print(name,'fixed PCHIP interior rounding range Hz',np.round([min(r['round_drop'] for r in group),max(r['round_drop'] for r in group)],6))
        group=[r for r in results if r['site']==name and r['method']=='cubic']
        print(name,'sample-preserving cubic plus sinusoid range Hz',np.round([min(r['smooth_drop'] for r in group),max(r['smooth_drop'] for r in group)],6))
    assert np.max(abs(bump(np.arange(len(base)),.6)[0]))<1e-12
if __name__=='__main__':run()
