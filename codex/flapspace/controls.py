from compare import *
def test():
    rng=np.random.default_rng(378281); N=4096
    # known cluster versus isolated or region-wide disturbances on smooth year factors
    factor=rng.uniform(.86,1.14,(21,N,1));base=rng.uniform(45,90,(N,45))
    train=base*factor
    e=np.median(train,axis=0)
    target=base*rng.uniform(.95,1.05,(N,1))
    # nuisance controls for clouds in other years and in the target
    masks=tile(np.stack([calc(y,d) for y,d in tasks()]))
    n=np.isfinite(masks).sum(2)
    m=np.nanmean(masks,axis=2)
    def scoreG(a):return compact(np.log(a/e))[:,R]
    assert np.max(np.abs(scoreG(target)))<1e-12
    t=target.copy();t[:,neigh(R)+[R]]*=1.6
    assert np.max(np.abs(scoreG(t)))<1e-12
    t=target.copy();t[:,R]*=1.6
    np.testing.assert_allclose(scoreG(t),np.log(1.6))
    l,z,top,ok=metric(np.vstack((train[:,0],t[0:1])),np.full((22,45),5760),.50)
    assert top[-1,R]==1 and l[-1,R]>l[-1,neigh(R)].max()
    t=target.copy();t[:,neigh(R)[0]]=np.nan
    assert np.isnan(scoreG(t)).all()
    print(N,'each of uniform, cluster, isolated and missing-neighbor controls passed')
    # scramble observed records across years independently per box.
    # comparators conditional on a 2014-eligible reference year and eligible peer positions.
    l,z,top,g=metric(m,n,.5)
    ix=np.isfinite(l[Y])
    a=np.zeros((N,45))+np.nan;h=a.copy()
    for k in np.flatnonzero(ix):
        j=rng.choice(np.flatnonzero(np.isfinite(l[:,k])),size=N)
        a[:,k]=l[j,k]
        h[:,k]=top[j,k]
    assert not np.any(np.isfinite(compact(a)[:,R]))
    chosen=(np.nanargmax(a,axis=1)==R)
    num_around=(h[:,neigh(R)+[R]]==1).sum(axis=1)
    num_total=(h==1).sum(axis=1)
    print('Independent-year resampling (synthetic), trials',N,'reference top by change',chosen.sum(),'any five or more firsts',(num_total>=5).sum(),'at least five firsts in reference neighborhood',(num_around>=5).sum())
    # actual analogs and adversarial comparison allowing any 3x3 center instead of fixed.
    with open('regional.csv','w') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(['year','eligible','total_records','ctr_eligible','ctr_records','max_3x3_records','center_ids'])
        for i,row in enumerate(top):
            scores={k:int((row[neigh(k)+[k]]==1).sum()) for k in range(45) if len(neigh(k))==8}
            mx=max(scores.values())
            w.writerow([2003+i,int(np.isfinite(row).sum()),int((row==1).sum()),int(np.isfinite(row[neigh(R)+[R]]).sum()),scores[R],mx,' '.join(str(k) for k,d in scores.items()if d==mx)])
if __name__=='__main__':
    with warnings.catch_warnings():
        warnings.simplefilter('ignore',RuntimeWarning);test()
