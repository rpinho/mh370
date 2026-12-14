"""Independent tests of sparse-outcome, censoring, and quadrature calculations."""
import csv,json,math,hashlib
from pathlib import Path
from collections import Counter
from datetime import date
import numpy as np
from scipy.stats import hypergeom
from scipy.special import roots_jacobi,roots_hermitenorm

r=json.load(open('results.json'))
cohort=list(csv.DictReader(open('100.csv')))
s=json.load(open('wa_beach_unblind.json'))
ends={i:(d,float(y),float(x),int(k)) for i,d,y,x,k in list(csv.reader(open('ends.csv')))[1:]}
for z in cohort:
    d,y,x,k=ends[z['id']]
    ok=k==1 and 0<(date.fromisoformat(d[:10])-date.fromisoformat(z['date'])).days<=1095
    g=0
    if ok:
        if -36<=y<=-14 and 112.5<=x<=125.25: g=1
        if -36<=y<=5 and 18<=x<=65: g=2
    assert g==int(z['grounded'])

def quad(w,e):
    x,p=roots_jacobi(150,e-.5,w-.5)
    z,q=roots_hermitenorm(100)
    Q=(1+np.exp(.97*z[:,None])*(1+x)/(1-x))**-18
    return np.average(np.average(Q,axis=0,weights=q),weights=p)

for tag,f,m in [('proxy','model_a_gdp',''),('physical','model_b_physical',''),('windhigh','model_b_physical','windhigh_'),('wind0','model_b_physical','wind0_'),('shift','model_b_physical','lonshift_')]:
    est=r[tag]['34v40']['K18_Rlognormal_iid']
    for i,expect in zip([7,10],est[:2]):
        val=quad(s[f][m+'n_wa'][i],s[f][m+'n_wio'][i])
        assert abs(val/expect-1)<1e-4,(tag,val,expect)
assert abs(r['100']['fisher_less']-math.comb(31,9)/math.comb(41,9))<1e-6

# Check aggregate incidence by inverse probability of censoring.
for j,(lo,hi) in enumerate([(20,30),(32,36),(38,40)]):
    rows=[z for z in cohort if lo<=int(z['south'])<=hi]
    weights=1/len(rows)
    F=[0.,0.]
    for t in sorted(set(float(z['end_days'] or z['observed_span_days']) for z in rows)):
        if t>1095:break
        n=len(rows)
        events=[z for z in rows if float(z['end_days'] or z['observed_span_days'])==t]
        for z in events:
            if int(z['grounded']): F[int(z['grounded'])-1]+=weights
        rows=[z for z in rows if z not in events]
        if rows:weights*=(n-sum(z['code'] in ('1','2') for z in events))/len(rows)
    assert np.allclose(F,r['100']['cumulative_incidence'][j]['F'],atol=.000005)
# Fixed known destinations within entry-year strata, varying group assignments.
rng=np.random.default_rng(567)
n=50000
est=np.zeros(n,int)
p=1.
strata=0
for year in range(2005,2025):
    hits=[z for z in cohort if int(z['date'][:4])==year and int(z['south'])>=32 and z['grounded']!='0']
    m=len(hits)
    if m==0:continue
    ng=sum(z['grounded']=='1' for z in hits)
    ns=sum(int(z['south'])<=36 for z in hits)
    if ns:
        est+=rng.hypergeometric(ng,m-ng,ns,n)
        p*=math.comb(m-ng,ns)/math.comb(m,ns)
    strata+=int(ng>0 and ns>0)
assert abs((est==0).mean()-p)<.01
o=dict(stratified_year_only=dict(n=n,informative_years=strata,p_exact=round(p,6),p_mc=round(float((est==0).mean()),6)))
print(o)
Path('strata.json').write_text(json.dumps(o,indent=2)+'\n')
