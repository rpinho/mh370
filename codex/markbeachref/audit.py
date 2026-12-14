"""Audit the zero-WA likelihood. Run on the vendored extracts."""
import math, csv, hashlib, json
from collections import Counter
from pathlib import Path
from functools import lru_cache
import numpy as np
from scipy.special import betaln, roots_jacobi, roots_hermitenorm
from scipy.stats import fisher_exact

def read(n):
    return list(csv.DictReader(open(str(n)+'.csv')))

def counts(rows):
    return [len(rows),*(sum(r['grounded']==j for r in rows) for j in ('1','2'))]

def subset(rows,l,u):
    return [r for r in rows if l<=int(r['south'])<=u]

def km(a,b,c,d):
    dr=math.pi/180
    q=math.sin((a-c)*dr/2)**2+math.cos(a*dr)*math.cos(c*dr)*math.sin((b-d)*dr/2)**2
    return 12742*math.asin(math.sqrt(q))

def event6():
    assert hashlib.sha256(Path('event6.csv').read_bytes()).hexdigest()=='f9cb3f8e47de3360d983ca14877d26b2831ef0e26cfdd8e7cc595f17fa4c6a19'
    rows=list(csv.reader(open('event6.csv')))[1:]
    assert len(rows)==613
    out={}
    for i,t,y,x,d,c in rows:
        for a,b in zip(S['lats'][6:],S['lons'][6:]):
            if km(a,b,float(y),float(x))<=100:
                assert t<d and c=='3'
                out.setdefault(str(-int(a)),set()).add(i)
    assert out=={'32':{'300234011279030'}}
    return {k:sorted(v) for k,v in out.items()}

def aj(rows):
    # Code 1 outside target boxes and code 2 are competing terminations.
    # Other losses are censored at metadata end or last cached daily fix.
    follow=np.array([float(r['end_days'] or r['observed_span_days']) for r in rows])
    comp=np.array([r['code'] in ['1','2'] for r in rows])
    g=np.array([int(r['grounded']) for r in rows])
    F=np.zeros(2)
    survival=1.
    for t in np.unique(follow[comp & (follow<=1095)]):
        at=(follow>=t).sum()
        events=(follow==t)&comp
        F+=survival*np.array([(events&(g==z)).sum() for z in [1,2]])/at
        survival*=1-events.sum()/at
    return dict(F=list(F.round(5)),risk=[int((follow>=t).sum()) for t in [365,730,1095]])

@lru_cache(None)
def posterior(w,e):
    # Jeffreys beta on WA fraction among known destinations.
    x,p=roots_jacobi(80,e-.5,w-.5)
    return (x+1)/2,p/p.sum()

def predictive(w,e,k,ratio=None,kap=None):
    x,p=posterior(w,e)
    if ratio is None:
        z,b=roots_hermitenorm(48)
        R=np.exp(.97*z)
    else:
        R,b=np.array([ratio]),np.array([1.])
    q=(R[:,None]*x)/(1-x+R[:,None]*x)
    if kap is None:
        P=(1-q)**k
    else:
        P=np.exp(betaln(q*kap,(1-q)*kap+k)-betaln(q*kap,(1-q)*kap))
    return float((b/b.sum())@P@p)

def scenarios(a,b):
    out={}
    for K in (3,10,16,18):
        for R in (0,.15,1,6.7,None):
            for kap in (None,2):
                x,y=(predictive(w,e,K,R,kap) for w,e in [a,b]) if R!=0 else (1,1)
                if R==1 and kap is None:
                    for (w,e),z in zip([a,b],[x,y]):
                        assert abs(z-math.exp(betaln(w+.5,e+.5+K)-betaln(w+.5,e+.5)))<1e-9
                out[f'K{K}_R{R if R!=None else "lognormal"}_{"iid" if kap is None else "kappa2"}']=[float(f'{t:.7g}') for t in (x,y,x/y)]
    return out

def test_controls():
    rng=np.random.default_rng(370241)
    N=20000
    # Compare independent groups of 9 vs 32 known outcomes. Positive values imply lower WA share in the smaller group.
    p=.25
    def score(x,y): return 9*y-32*x
    a=rng.binomial(9,p,N)
    b=rng.binomial(32,p,N)
    null=score(a,b)
    rng2=np.random.default_rng(8837)
    threshold=int(np.quantile(null,.95,method="higher"))
    scrambled=np.array([score(9-int(v[:9].sum()),32-int(v[9:].sum())) for v in (rng2.permutation(np.arange(41)>=10) for _ in range(N))])
    weak=score(rng.binomial(9,.08,N),rng.binomial(32,.31,N))
    strong=score(rng.binomial(9,.02,N),rng.binomial(32,.65,N))
    # Independent draws via a matched pair of Poisson recoveries.
    a=rng.poisson(1.2,200000)
    b=rng.poisson(4.8,200000)
    empirical=(a[(a+b)==6]==0).mean()
    assert abs(empirical-.8**6)<.01
    assert (strong>threshold).mean()>.98 and (scrambled>threshold).mean()<.07
    # Exact conditional permutation p values for sparse counts. Reject only if p <= .05.
    def exact(x,y):
        return float(fisher_exact([[x,9-x],[y,32-y]],alternative='less').pvalue)
    cache={score(x,y):exact(x,y) for x in range(10) for y in range(33)}
    # Equal scores at both extremes (no WA or all WA) have p=1.
    assert cache[0]==1.
    def rejection(arr):
        return round(sum(cache[v]<=.05 for v in arr)/N,5)
    checks=dict(N=N,null=rejection(null),scrambled=rejection(scrambled),weak=rejection(weak),strong=rejection(strong),poisson_check=round(float(empirical),6))
    assert max(checks['null'],checks['scrambled'])<.055 and checks['strong']>.95
    return checks

A=json.load(open('wa_beach_unblind.json'))
S=A['model_a_gdp']
T=A['model_b_physical']
full=read('entries')
assert len(full)==len({(r['id'],r['south']) for r in full})==1894
assert len(set(r['id'] for r in full))==526
out={'event6':event6(),'checks':test_controls(),'unique_ids':526,'entries':1894}
for z in ['1','2']:
    proxy=[r for r in full if r['proxy']==z]
    out['proxy_grounding_'+z]=[len({r['id'] for r in proxy}),len({r['id'] for r in proxy if r['grounded']==z})]
assert out['proxy_grounding_1']==[43,23]
out['all_boxes']={i:counts(subset(full,i,i)) for i in range(20,41,2)}
for i,n in enumerate(out['all_boxes'].values()):
    assert n[0]==S['n_pass'][i]
for radius in (100,150,200):
    rows=read(radius)
    assert len(rows)==len({r['id'] for r in rows})
    groups=[(20,30),(32,36),(38,40)]
    sub={}
    for k,f in [('all',lambda r:True),('undrogued',lambda r:r['und']=='1'),('feb_apr',lambda r:r['date'][5:7] in ['02','03','04']),('pre2022',lambda r:r['date']<'2022')]:
        bands=[list(filter(f,subset(rows,l,u))) for l,u in groups]
        sub[k]=list(map(counts,bands))
        if k=='all':
            sub['cumulative_incidence']=list(map(aj,bands))
    sub['individual']={i:counts(subset(rows,i,i)) for i in range(20,41,2)}
    sub['end_codes']=Counter(r['code'] for r in rows)
    sub['pairs']=scenarios(sub['all'][1][1:],sub['all'][2][1:])
    sub['fisher_less']=round(float(fisher_exact([r[1:] for r in sub['all'][1:]],alternative='less').pvalue),6)
    out[str(radius)]=sub
assert out['100']['all']==[[144,1,31],[52,0,9],[139,10,22]]
assert out['100']['undrogued']==[[82,1,19],[33,0,8],[115,8,21]]
for tag,model,prefix in [('proxy',S,''),('grounded',None,''),('physical',T,''),('wind0',T,'wind0_'),('windhigh',T,'windhigh_'),('shift',T,'lonshift_')]:
    def pair(lat):
        if model is None: return out['all_boxes'][lat][1:]
        return [model[prefix+'n_'+k][(lat-20)//2] for k in ('wa','wio')]
    out[tag]={f'34v{lat}':scenarios(pair(34),pair(lat)) for lat in (32,36,38,40)}
Path('results.json').write_text(json.dumps(out,indent=2,allow_nan=False)+'\n')
print(out['checks'])
for rad in ['100','150','200']:
    v=out[rad]
    print(rad,v['all'],v['cumulative_incidence'],v['fisher_less'],v['end_codes'])
    for K,R,D in [(18,'lognormal','iid'),(18,'1','iid'),(18,'0.15','iid'),(3,'0.15','kappa2'),(3,'lognormal','iid')]:
        print(K,R,D,v['pairs'][f'K{K}_R{R}_{D}'])
for t in ['proxy','grounded','physical','wind0','windhigh','shift']:
    print(t,[v['K18_Rlognormal_iid'][2] for v in out[t].values()])
