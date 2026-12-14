from inputs import *
from scipy.special import ndtri

# Independent stratified latitude quantiles of each mode, projected forward
# to signed along distance. Compare finite bins after boundary truncation.
raw=load('paired')
den=16384
u=ndtri((np.arange(den)+.5)/den)
baseline=scatter(shifted(raw['along_ne_nm']),binids(raw['across_nm']))/len(raw)
alternative=np.zeros_like(baseline)
for p,m,sd in zip([.45,.4,.15],mu,[.4,.85,.35]):
    start=np.interp(m+sd*u,g.la,g.dist)
    for row in raw:
        off=row['along_ne_nm']
        js=np.searchsorted(g.d,row['across_nm'])-1
        count=np.diff(np.searchsorted(start+off,g.s))
        alternative[:,js]+=p*count/(den*len(raw))
tv=np.abs(alternative-baseline).sum()/2
print('Independent 14745600-point forward projection TV',round(tv,8))
assert tv<.001

data=list(csv.DictReader(open('effects.csv')))
lookup=lambda r: tuple(r[k] for k in ['design','sign','rat','mix','drift','mask'])
ref={lookup(r):r for r in data if r['model']=='across'}
for r in data:
    if r['rat']=='0': assert float(r['tv_vs_across'])==0
    assert 0<float(r['rat_retained'])<=1+1e-12
for design in ['paired','crossed','local']:
    eligible=[r for r in data if r['design']==design and r['sign']=='both' and r['model']=='joint' and float(r['rat'])>0]
    assert len(eligible)==54
    diff=[r for r in eligible if float(r['gap'])*float(ref[lookup(r)]['gap'])<0]
    print(design,len(diff),'disk order flips in 54 scenarios and',sum(any(r[k]!=ref[lookup(r)][k]for k in ('i','j'))for r in eligible),'peak changes')
    for r in diff: print(*lookup(r),'from/to pp',round(100*float(ref[lookup(r)]['gap']),4),round(100*float(r['gap']),4))
for r in csv.DictReader(open('uncertainty.csv')):
    if r['sign']=='both' and r['mask']=='strip' and r['drift']=='all' and r['region']=='north_minus_south' and r['comparison'] in ('joint_rat50','joint','joint_minus_across'):
        print(r['design'],r['comparison'],'gap/CI pp',*[round(100*float(r[k]),4)for k in ('estimate','low','high')])
