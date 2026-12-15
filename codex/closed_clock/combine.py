from preflight import *
from clock import ray,get_profiles,points,write,bounds
import csv,sys
from concurrent.futures import ProcessPoolExecutor
F=dict(np.load('fields.npz'))
def read(name):return list(csv.DictReader(open(name+'.csv')))
prior={(r['era'],int(r['n']),int(r['delta'])):float(r['filled_late_s'])+2998-1169.416-524.3311555845966 for r in read('timing') if r['site']=='SE'}
_,_,dist0=g.inv(*station,92.435,-35.87045)
def evaluate(r):
    site=(float(r['lon']),float(r['lat']));hit=float(r['hit'])
    az,_,dist=g.inv(*station,*site)
    available=2998-1169.416-hit
    ok=all(float(r[x])<cut for x,cut in [('casmax',330),('machmax',.85),('maxload',2.),('maxcl',1.2)]) and float(r['minload'])>.1
    airjump=float(r['speedjump'])>.1
    timing='inherited'
    if r['bto0']:
        b=np.array([float(r[y]) for y in ['bto0','bto8']])
        f=np.array([float(r[y]) for y in ['bfo0','bfo8']])
        w=1/np.square([63.,43.])
        timing='pass' if all(abs(b)<[63,43]) and all(abs(f)<13) and abs(b@w)/np.sqrt(sum(w))<=1.001 else 'fail'
    prefix=dict(schedule=r['name'],product=r['product'],mode=r['mode'],solver=r['engine'],hit=hit,
        screening_load=int(ok),jump=int(airjump),burst=timing,range_km=dist/1e3,bearing=az%360,
        off_direction=az%360-260.41,fixed1485=dist/1485-available,required=dist/available)
    rows=[]
    for tag,n in [('A5B4',160),('A5B4',80),('annual',80),('B5C2',80)]:
        L,x,y=points(site,station,n);assert abs(L-dist)<1.e-5
        assert x.min()>F['lon'].min() and x.max()<F['lon'].max() and y.min()>F['lat'].min() and y.max()<F['lat'].max()
        z,C=get_profiles(F,tag,x,y)
        for delta in (0,1,3,5,10):
            speeds=np.array([q[0] if (q:=ray(z,col,delta)) is not None else np.nan for col in C])
            valid=np.flatnonzero(np.isfinite(speeds)); assert len(valid)>0
            nearest=valid[np.argmin(abs(np.arange(n)[:,None]-valid[None,:]),axis=1)]
            fill=np.sum(L/n/speeds[nearest])
            alt=prior[tag,n,delta]*dist/dist0
            if r['name']=='reference':assert abs(alt-fill)<1.e-5
            low,stress,high=bounds(speeds[valid],L/1000,n)
            assert low<=fill<=high
            rows.append(dict(**prefix,tag=tag,n=n,offset=delta,missing_km=L/1000*(1-len(valid)/n),
                arrival_error=fill-available,scaled_error=alt-available,change_from_SE=fill-prior[tag,n,delta],
                fast_gap=low-available,fast_stress=stress-available,slow_gap=high-available))
    return rows
def run():
    test()
    data=read('weather')
    ref=dict(data[0],name='reference',lon=92.435,lat=-35.87045)
    evaluate(ref)
    with ProcessPoolExecutor(3) as pool:
        allrows=list(pool.map(evaluate,data))
    rows=[z for group in allrows for z in group]
    pairs=[]
    for j,r in enumerate(data):
        if r['engine']!='ground':continue
        k=next(i for i,s in enumerate(data) if s['engine']=='air' and all(r[y]==s[y] for y in ['name','product','mode','start']))
        a,b=allrows[j],allrows[k]
        maxdiff=max(abs(p['arrival_error']-q['arrival_error']) for p,q in zip(a,b))
        assert maxdiff<.01,maxdiff
        pairs.append(dict(name=r['name'],product=r['product'],mode=r['mode'],max_s=maxdiff))
    out=[]
    for a in allrows:
        p=a[0]
        if p['solver']=='ground':continue
        err=[v['arrival_error'] for v in a]
        out.append(dict(**{k:p[k] for k in list(p)[:13]},primary=p['arrival_error'],min_s=min(err),max_s=max(err),matches=sum(abs(e)<=2 for e in err),fastest=min(v['fast_stress'] for v in a),
        slowest=max(v['slow_gap'] for v in a),max_scale_error=max(abs(v['scaled_error']-v['arrival_error']) for v in a),
        min_missing=min(v['missing_km'] for v in a),max_missing=max(v['missing_km'] for v in a)))
    print('rows, primary scenarios, independent checks',len(rows),len(out),len(pairs))
    write('combined.csv',rows);write('summary.csv',out);write('agreement.csv',pairs)
if __name__=='__main__':run()
