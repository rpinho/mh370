"""Illustrative stationary geometry and common-mode tests. Never a measured baseline."""
import numpy as np
from itertools import combinations
from analyse import read,group,pairs,disjoint,save,model_range
from controls import interval
from pathlib import Path
import pymupdf as pdf
P=np.array([[18118.9,38081.8,706.7],[18119.6,38081.5,727.9],[18120.3,38081.2,748.7],
            [18120.9,38080.9,769.2],[18121.6,38080.6,789.4],[18122.2,38080.3,809.1],
            [18122.9,38080.0,828.5]])*1000.
A=np.array([-1293.,6238.3,303.5])*1000.
G=np.array([-2368.8,4881.1,-3342.])*1000.
V=np.array([[2.16,-1.07,63.90],[2.12,-1.14,59.80]])
F=np.array([1646.6525,3615.1525])*1e6/299792458
def state(t,mode,p=P):
    # t in seconds since 16:00, p optionally batched.
    x=np.asarray(t)
    if mode=='velocity':
        dt=(x-1800)[...,None]
        acc=np.diff(V,axis=0)[0]/900.
        return P[-1]+dt*(V[0]+.5*dt*acc),V[0]+acc*dt
    exp=np.arange(int(mode)+1)
    g=np.power(np.arange(-3.,4.)[:,None],exp)
    k=np.linalg.pinv(g)@p
    arg=(x[...,None]-900.)/300.
    return arg**exp@k,((arg**np.maximum(exp-1,0))*exp/300.)@k
def link(t,mode,p=P):
    s,v=state(t,mode,p)
    def rate(a):
        y=s-a
        return -np.sum(y*v,axis=-1)/np.linalg.norm(y,axis=-1)
    return np.stack([rate(A),rate(G)],axis=-1)*F
def verify():
    def normalized(pg):
        return ' '.join(pg.get_text().split()).replace('·','.').replace('−','-')
    source=pdf.open('../../markstartup15/src/raw/inmarsat.pdf')
    for j,row in enumerate(P):
        assert ('16:%02d:00 '%(5*j)+' '.join('%.1f'%(a/1000) for a in row)) in normalized(source[4])
    for row in V:
        assert ' '.join('%.5f'%(v/1000) for v in row) in normalized(source[9]).replace('- ','-')
    report=pdf.open('../../flapregistry/raw/report.pdf')
    assert '1627:37 UTC' in normalized(report[46]) and '1627:31 UTC' in normalized(report[331])
    lib=pdf.open('../../markstartup15/src/raw/holland.pdf')
    assert '16:41:43Z' in normalized(lib[0])
    f=link([1800.],'velocity')[0]
    print('Table 4 Doppler Hz 16:30',np.round(f,6),'predicted with 150 and 29',round(sum(f)+179,6))
    assert np.array_equal(np.round(f),[-6.,-85.])
    # Range derivative independently differenced at uniform epochs.
    t=np.linspace(1,1799,8192)
    def path(t):
        s=state(t,'2')[0]
        return np.column_stack([np.linalg.norm(s-x,axis=1) for x in [A,G]])@F
    e=np.max(abs((path(t-.1)-path(t+.1))/.2-link(t,'2').sum(-1)))
    assert e<1e-5
    print('Stationary range derivative control, 8192 max Hz error',round(e,8))
def compare():
    rows=read();groups=group(rows)
    pre=[r for r in rows if r.session=='pre' and r.kind=='R']
    gr=[tr for tr in groups.values() if tr[0] in pre]
    train,=[rs for rs in gr if len(rs)==27]
    assert train[0].utc=='16:06:34.906'
    allpairs=[q for q in pairs(pre) if q.cut=='6to10' and q.rel!='other']
    for mode in ['same','same_code']:
        close=[q for q in allpairs if abs(q.ms-8027)<=250 and
               (mode=='same' or q.rel=='same_code')]
        print(mode,'within .25 of 8.027',[(p.x.id,p.y.id,p.ms,p.d) for p in close])
    pairs27=[q for q in allpairs if q.x in train and q.y in train]
    print('27-record train provides',len(pairs27),'pairs and',len(list(disjoint(pairs27))),'nonoverlap')
    times=np.array([r.time/1000 for r in pre]);measured=np.array([r.f for r in pre])
    subset=[(q,p) for q,p in combinations(pairs27,2) if q.y.time<p.x.time]
    assert all(q.x.time<p.x.time for q,p in subset)
    ids=np.array([[q.x.id,q.y.id,p.x.id,p.y.id] for q,p in subset])
    tags=np.array([len({q.x.code,q.y.code,p.x.code,p.y.code})==1 for q,p in subset])
    idx=np.searchsorted([x.id for x in pre],ids)
    n=len(ids)
    data=[];stats=[]
    def slopes(y):
        for a,b in combinations(range(len(train)),2):
            yield max(abs(y[a]-y[b])-1,0)*1000/(train[b].time-train[a].time)
    r_idx=np.array([pre.index(r) for r in train])
    for label in ['raw','2','3','velocity']:
        shift=np.zeros(len(pre)) if label=='raw' else link(times,label).sum(-1)
        y=measured-(shift-shift[r_idx[0]])
        short=np.array([shift[pre.index(q.y)]-shift[pre.index(q.x)] for q in allpairs])
        print('model',label,'max |6–10s change|',round(max(abs(short)),6),
              'train drift',round(np.ptp(shift[r_idx]),6),'frequency fit extra',round(model_range(y[r_idx])[2],6),
              'min slope',round(max(slopes(y[r_idx])),6))
        for gr0 in gr:
            k=[pre.index(r) for r in gr0]
            stats.append([label,gr0[0].train,len(gr0),np.ptp(shift[k]),*model_range(y[k])])
        z=y[idx].reshape(-1,2,2).mean(axis=-1)
        contrast=abs(z[:,1]-z[:,0])
        for test,mask in [('all',np.ones(n,dtype=bool)),('same_class',tags)]:
            worst=np.argmax(np.where(mask,contrast,-1))
            drop=[max(contrast[mask&~np.any(ids==r.id,axis=1)]) for r in train]
            print(label,test,'comparisons',mask.sum(),'max contrast',round(contrast[worst],6),
                  'records',ids[worst],'min after deleting one row',round(min(drop),6))
        for i,row in enumerate(ids):
            data.append([label,*row,int(tags[i]),*z[i],contrast[i],max(0.,contrast[i]-1)])
    save('contrasts','trend i j k l same_class first_pair second_pair contrast after_rounding',data)
    save('corrected','trend train n shift_range lo hi extra',stats)
    rng=np.random.default_rng(41237)
    for label in ['2','3']:
        trials=P+rng.uniform(-50,50,(8192,7,3))
        pred=link(times,label,trials).sum(-1)
        steps=np.array([pred[:,pre.index(q.y)]-pred[:,pre.index(q.x)] for q in allpairs])
        print('8192 coordinate perturbations model',label,'max movement short',round(np.max(abs(steps)),6),
              'max movement train',round(max(np.ptp(pred[:,r_idx],axis=1)),6))
if __name__=='__main__':verify();compare()
