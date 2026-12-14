from archive import *
from outcomes import read
def gaps(x,cut,reps=1):
    u=np.sort(x)
    groups=np.split(u,np.flatnonzero(np.diff(u)>cut)+1)
    return np.diff([np.median(g) for g in groups if len(g)>=reps])
def together():
    r=read('fit')
    phase=-np.array([float(f['offset'])/float(f['pitch']) for f in r])
    ratio=np.array([float(f['ratio']) for f in r])
    # All sites share one angular phase displacement.
    shift=np.arange(65536)/65536
    def score(a):
        return np.cos(TAU*a).mean(axis=-1),((abs(a+ratio/2-.25)+abs(a-ratio/2+.25))/2).mean(axis=-1)
    h=score(phase)
    c,q=score(wrap(phase+shift[:,None],1.))
    print('shared phase',h,'family corrected upper tails for two scores',
        min(1,2*(c>=h[0]-1e-10).mean()),min(1,2*(q<=h[1]+1e-10).mean()))
def verify():
    rnd=np.random.default_rng(92211)
    ok=bad=0
    for i in range(4096):
        p=rnd.integers(400,4001)
        y=np.repeat(np.arange(11)*p,4)+rnd.uniform(-30,30,44)
        d=gaps(y,150)
        ok+=len(d)==10 and abs(np.median(d)-p)<60
        scrambled=rnd.uniform(0,10*p,44)
        alt=gaps(scrambled,150)
        bad+=len(alt)==10 and abs(np.median(alt)-p)<60
    assert ok==4096 and bad<64
    print('jittered and scrambled recoveries',ok,bad)
def main():
    pts=np.vstack(load())
    pts=pts[(pts[:,3]>=1.3)&(pts[:,3]<=2.4)&(pts[:,4]>=0)&(pts[:,4]<360)]
    en=np.array([project(lat,lon,pts[:,1],pts[:,2]) for lat,lon in centers()])
    d=np.linalg.norm(en,axis=2)
    free=d.min(0)>2000
    early=pts[:,0]<(datetime(2015,7,1)-zero).total_seconds()/3600
    with open('check.csv','w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('id data cut reps gaps median q25 q75'.split())
        for j,a in enumerate(en):
            use=free&(d[j]<=15000)
            deg=mode(pts[use,4])
            z=rotate(a[use&(abs(wrap(pts[:,4]-deg))<=10)],deg)[1]
            vals=[float(t['offset_m']) for t in read('surface') if t['gap_limit']=='2.5' and int(t['id'])==j+1]
            for tag,data,reps in [('reports',z,1),('repeat',z,2),('chords',vals,1)]:
                for cut in (100,150,250):
                    sep=gaps(data,cut,reps)
                    stat=np.quantile(sep,[.5,.25,.75]).round(2) if len(sep) else ['']*3
                    w.writerow([j+1,tag,cut,reps,len(sep),*stat])
    with open('periods.csv','w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('id sample aligned pitch offset strength lanes valid'.split())
        for label,period in [('early',early),('later',~early)]:
            for j,a in enumerate(en):
                use=free&(d[j]<=15000)&period
                deg=mode(pts[use,4]) if use.any() else 0
                good=use&(abs(wrap(pts[:,4]-deg))<=10)
                if good.sum()<20:
                    w.writerow([j+1,label,int(good.sum()),'','','','',0]);continue
                _,p,off,s,k,_,_=fit(a[good],deg)
                w.writerow([j+1,label,int(good.sum()),p,round(off,3),round(s,6),k,int(k>=4 and s>=.5)])
    for tag in ('reports','repeat','chords'):
        for cut in ('100','150','250'):
            vals=[float(r['median']) for r in read('check') if r['data']==tag and r['cut']==cut and r['median']]
            print(tag,cut,len(vals),'median quartiles',np.quantile(vals,[.25,.5,.75]).round(2))
if __name__=='__main__':verify();together();main()
