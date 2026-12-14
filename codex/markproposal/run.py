from concurrent.futures import ProcessPoolExecutor
import json
import numpy as np
from scipy.special import logsumexp

from forward import DATA, SIGMA, LOW, WIDTH, forward
from proposal import proposal, normalize, ess
from controls import controls

N=65536
DESIGNS=[
    (241381, dict(nlat=42,nfl=28,origin=.4,scale=1.10,temp=1.5,floor=.14)),
    (711023, dict(nlat=55,nfl=23,origin=.6,scale=1.35,temp=2.5,floor=.25)),
    (394733, dict(nlat=61,nfl=34,origin=.5,scale=1.06,temp=1.3,floor=.09)),
]
def run_seed(item):
    seed,config=item
    rng=np.random.default_rng(seed)
    def res(x):
        return (forward(x,.075)[0]-DATA)/SIGMA
    prop=proposal(res,**config)
    x=prop.sample(rng,N)
    inside=((x>=0)&(x<1)).all(1)
    # Outside-box draws contribute zero to all estimators and count in N.
    x=x[inside]
    rows=dict(params=LOW+WIDTH*x,seed=np.full(len(x),seed),log_q=prop.logq(x))
    chunks=[forward(x[i:i+5000]) for i in range(0,len(x),5000)]
    for k in ['arc7_lat','arc7_lon','chi2_total','chi2_bto','chi2_bfo',
              'fuel_margin_kg','fuel_ok','mekar_ok']:
        rows[k]=np.concatenate([r[k] for _,r in chunks])
    rows['std_resid']=(np.concatenate([y for y,_ in chunks])-DATA)/SIGMA
    print(seed,len(x),flush=True)
    return rows

def logweights(rows):
    fuel,mekar=rows['fuel_ok'],rows['mekar_ok']
    h=np.where(mekar,-rows['log_q'],-np.inf)
    c2=rows['chi2_total']
    return {'weight':np.where(fuel,h-.5*c2,-np.inf),
            'weight_no_fuel':h-.5*c2,
            'weight_wide':np.where(fuel,h-.25*c2,-np.inf),
            'weight_soft':h-.5*(c2+(rows['fuel_margin_kg']/2500.)**2)}

def describe(rows,total):
    stats={}
    lat=rows['arc7_lat']
    order=np.argsort(lat)
    for k,lw in logweights(rows).items():
        w=normalize(lw)
        q=np.interp([.025,.5,.975],np.cumsum(w[order]),lat[order])
        stats[k]={'ess':ess(w),'max_w':float(w.max()),
                  'mean_lat':float(w@lat),'mean_lon':float(w@rows['arc7_lon']),
                  'mean_cruise':(w@rows['params']).tolist(),
                  'lat_quantiles':q.tolist(),'chi2_le_24':float(w@(rows['chi2_total']<=24)),
                  'log_kernel_integral':float(logsumexp(lw)-np.log(total))}
    return stats

def main():
    test=controls()
    with ProcessPoolExecutor(max_workers=3) as pool:
        runs=list(pool.map(run_seed,DESIGNS))
    rows={k:np.concatenate([r[k] for r in runs]) for k in runs[0]}
    for k,lw in logweights(rows).items(): rows[k]=normalize(lw)
    stats={'controls':test,'designs':DESIGNS,'draws_per_seed':N,
           'retained':len(rows['params']),'pooled':describe(rows,len(runs)*N),
           'per_seed':{str(r['seed'][0]):describe(r,N) for r in runs}}
    print(json.dumps(stats['pooled'],indent=2),flush=True)
    np.savez_compressed('samples.npz',**rows)
    with open('summary.json','w') as f: json.dump(stats,f,indent=2)

if __name__=='__main__': main()
