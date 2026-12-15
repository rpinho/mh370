from measure import *
def synthetic():
    rng=np.random.default_rng(23458)
    s=np.sort(rng.uniform(-100,100,31))
    n=8192
    injected=rng.uniform(-.15,.15,n)
    data=s[:,None]*injected/100+rng.normal(size=n)
    a=slopes(s,data)
    assert np.max(abs(a-injected))<1e-12
    noise=rng.normal(scale=.025,size=data.shape)
    obs=data+noise
    d=slopes(s,obs)
    assert np.max(abs(np.linalg.lstsq(np.stack([s/100,np.ones_like(s)],1),obs,rcond=None)[0][0]-d))<1e-12
    shuffled=np.take_along_axis(obs,np.argsort(rng.random(size=data.shape),axis=0),axis=0)
    print('injected, shuffled correlation',np.corrcoef(d,injected)[0,1],np.corrcoef(slopes(s,shuffled),injected)[0,1])
    assert np.corrcoef(d,injected)[0,1]>.98 and abs(np.corrcoef(slopes(s,shuffled),injected)[0,1])<.05
    b=summary(obs-data)
    assert np.max(abs(b-np.std(noise,axis=0)))<1e-12
    print('8192 demeaned height recoveries, synthetic preferred over inverted',np.mean(b<summary(obs+data)))
    assert np.mean(b<summary(obs+data))>.94
def metadata():
    assert 'SLA: RADS4' in Path('../source.xml').read_text()
    assert b'0.001' in Path('../hy.das').read_bytes()
    rows=[]
    for line in Path('../total.inv').read_text(errors='replace').splitlines():
        data=line.split()
        if len(data)>=6 and data[0].isdigit() and data[2]<='2014/03/23' and data[3]>='2014/03/08':
            rows.append(data[:6])
    assert len(rows)==15 and all(r[4].endswith('W') for r in rows)
    print('JASADCP records overlapping interval',len(rows),sorted(set(r[4] for r in rows)))
def physical():
    # Actual temporal axes vs independent trilinear recomputation
    rng=np.random.default_rng(50221)
    tests=rng.uniform([0,-37,89],[364,-33,96],(8192,3))
    for k in 'HB':
        F,_=model(k)
        ix=[];w=[]
        for a,t in zip(F.grid,tests.T):
            i=np.searchsorted(a,t)-1; ix.append(i);w.append((t-a[i])/(a[i+1]-a[i]))
        pred=sum(F.values[tuple(i+bit for i,bit in zip(ix,m))]*np.prod([r if b else 1-r for r,b in zip(w,m)],axis=0) for m in np.ndindex(2,2,2))
        assert np.max(abs(pred-F(tests)))<1e-12
        print(k,'8192 interpolation differences',np.max(abs(pred-F(tests))))
    # Pair tests time-aware
    records=list(csv.DictReader(open('inventory.csv')))
    for wh in ['FD','H','B']:
        valid=[r for r in records if r['where']==wh and float(r['near'])<=100]
        print('first within100',wh,min((r['utc'],r['near']) for r in valid))
        assert min(dt.datetime.fromisoformat(r['utc']) for r in valid)>zero+dt.timedelta(days=6)
    for wh in ['FD','H','B']:
        base=[r for r in csv.DictReader(open('pass.csv')) if r['where']==wh and r['radius']=='100' and float(r['sep'])<=(200 if wh=='FD' else 100)]
        diff=np.array([float(r['rmsH'])-float(r['rmsB']) for r in base])
        labels=np.array([r['track'][:2]for r in base])
        rng=np.random.default_rng(2250)
        signs=np.mean((rng.choice([-1,1],(8192,len(diff)))*diff).mean(1)>=np.mean(diff))
        print(wh,'equal-weight mean H-B, mission drop, single-pass drop interval cm, synthetic label sign share',np.round([np.mean(diff)*100,*[np.mean(diff[labels!=s])*100 for s in ['j2','sa','c2']],(sum(diff)-max(diff))*100/(len(diff)-1),(sum(diff)-min(diff))*100/(len(diff)-1),signs],5))
if __name__=='__main__':
    synthetic();metadata();physical()
