from core import *
from collections import Counter

def read():
    test=list(csv.DictReader(open('../../markfullscan/src/primary_refined.csv')))
    ctr={int(x['component']): np.array([float(x['test_lon']),float(x['test_lat'])]) for x in test if x['has_disk']=='yes'}
    assert len(ctr)==15
    fixes={}
    for i in range(1,5):
        text=Path(f'../../markshipdays/src/sc{i}.js').read_text()
        assert text.startswith('parse(')
        sequence=json.JSONDecoder().raw_decode(text,6)[0]['data']['SEABED CONSTRUCTOR']
        for t,lat,lon,*_ in sequence:
            assert t.endswith(':00Z')
            if t in fixes:assert fixes[t][:2]==(lon,lat)
            else:fixes[t]=(lon,lat,i)
    time=sorted(fixes)
    z=np.array([fixes[t]for t in time])
    ts=np.array([np.datetime64(t[:-1],'h').astype(int)for t in time])
    ts-=ts[0]
    print('Hourly UTC positions',len(ts),time[0],time[-1],'spacing hours',dict(Counter(map(int,np.diff(ts)))))
    for i in range(2):
        vals=np.unique(z[(z[:,0]>92)&(z[:,0]<96)&(z[:,1]>-35)&(z[:,1]<-32),i])
        print('longitude latitude'[i*10:i*10+9].strip(),'top increments in 1e-5 degree',Counter(map(int,np.rint(1e5*np.diff(vals)))).most_common(3))
    return ctr,z[:,:2],ts,time
def bestpair(d,ts,hours):
    # Find the true minimum with no censor for descriptive table.
    if hours==1:
        i=np.flatnonzero(np.diff(ts)==1)
        j=i+1
    else:
        j=np.flatnonzero(ts-ts[0]>=hours)
        jmin=np.searchsorted(ts,ts[j]-hours,side='right')
        i=np.array([np.argmin(d[:b]) for b in jmin])
    z=np.maximum(d[i],d[j])
    k=np.argmin(z)
    return z[k],i[k],j[k]
def detail(ctr,locs,ts,times):
    triples=np.flatnonzero(ts[2:]-ts[:-2]==2)
    rows=[];info=[];raw=[]
    for comp,c in ctr.items():
        d=dist(c[None,:],locs)[0]
        i=d.argmin()
        triple=np.maximum.reduce([d[triples+j]for j in [0,1,2]]).min()
        r=[comp,*c,times[i],d[i],*(int((d<=q).sum())for q in [1,2,5]),triple]
        for h in [1,12,24]:
            rad,a,b=bestpair(d,ts,h)
            r.append(rad)
            info.append([comp,h,rad,times[a],times[b],ts[b]-ts[a],d[a],d[b],np.diff(ts[a:b+1]).max(),d[a:b+1].max(),int((d[a+1:b]>10).any())])
        rows.append(r)
        raw.extend([[comp,times[j],*locs[j],d[j]] for j in np.flatnonzero(d<=5)])
    csvout('descriptive.csv','id lon lat utc_nearest single_km n1 n2 n5 triple_km consecutive_km separated12_km separated24_km',rows)
    csvout('pairs.csv','id rule_hours radius_km first_utc second_utc elapsed_h first_km second_km largest_gap_h largest_radius_km excursion_over10',info)
    csvout('fixes.csv','id utc lon lat km',raw)
    return np.minimum(cap,np.array([r[-3:-1]for r in rows]).ravel())
def analyse():
    ctr,locs,ts,times=read()
    direct=detail(ctr,locs,ts,times)
    rng=np.random.default_rng(seed)
    rows=[];passed=[];mats=[]
    for design,disp in zip(['annulus','corridor'],shifts(rng)):
        disp=np.vstack([[0,0],disp])
        m=np.hstack([measured(c,disp,locs,ts)for c in ctr.values()])
        mats.append(m)
        assert np.allclose(m[0],direct,atol=1e-7,rtol=0)
        marg,bonf,adj=ranks(m)
        passed.append((bonf[0]<=.05)&(adj[0]<=.05))
        print(design,'minimum km',round(m[0].min(),5),'smallest unadjusted, Bonferroni, family',*[round(a[0].min(),6) for a in [marg,bonf,adj]])
        for i,x in enumerate(m[0]):
            col=m[1:,i]
            rows.append([design,list(ctr)[i//2],['consecutive','separated'][i%2],x,int((col<=x).sum()),marg[0,i],bonf[0,i],adj[0,i],*np.percentile(col,[5,50,95])])
        idx=rng.choice(np.arange(1,len(m)),4096,replace=False)
        print(design,'pseudo-index adjusted hits per 4096',*[int((a[idx].min(1)<=.05).sum()) for a in (bonf,adj)])
    print('passing both designs',np.flatnonzero(np.logical_and(*passed)).tolist())
    csvout('ranks.csv','design id metric km_capped as_close rank bonferroni family_min p05_km median_km p95_km',rows)
    # Directional perturbations model coarse coordinate precision, not a calibrated error law.
    theta=np.arange(32)*2*np.pi/32
    disp=.2*np.c_[np.sin(theta),np.cos(theta)]
    sensitivity=[]
    for j,(comp,c) in enumerate(ctr.items()):
        z=measured(c,disp,locs,ts)
        for k in [0,1]:
            vals=z[:,k]
            col=mats[0][1:,2*j+k]
            bounds=[(1+(col<=v).sum())/(N+1)for v in [vals.min(),vals.max()]]
            sensitivity.append([comp,['consecutive','separated'][k],vals.min(),vals.max(),*bounds])
    csvout('jitter.csv','id metric min_km max_km nominal_annulus_rank_low nominal_annulus_rank_high',sensitivity)
if __name__=='__main__':analyse()
