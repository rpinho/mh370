"""Logged receive rows, not inferred independent physical bursts."""
from datetime import datetime
from types import SimpleNamespace
from collections import Counter,defaultdict
from itertools import combinations,groupby
import numpy as np
import csv
import controls
def save(name,head,rows):
    with open(name+'.csv','w') as fp:
        writer=csv.writer(fp,lineterminator='\n')
        writer.writerow(head.split())
        for row in rows:
            writer.writerow([f'{x:.7f}' if isinstance(x,(float,np.floating)) else x for x in row])
def read():
    rows=[]
    for i,r in enumerate(csv.DictReader(open('messages.csv')),1):
        t=datetime.strptime(r['date']+' '+r['utc'],'%d/%m/%Y %H:%M:%S.%f')
        ms=round((t-datetime(2014,3,7,16)).total_seconds()*1000)
        sess='pre' if ms<1651000 else ('move' if ms<2503000 else 'flight')
        rows.append(SimpleNamespace(**r,time=ms,session=sess,id=i,f=int(r['hz']),key=r['channel']+'_'+r['unit']))
    assert len(rows)==len({(r.time,r.key) for r in rows})==597
    assert all(x.time<=y.time for x,y in zip(rows,rows[1:]))
    return rows
def group(rows):
    z=defaultdict(list)
    for r in rows:z[r.session,r.key].append(r)
    for (session,k),rs in z.items():
        n=0
        for i,r in enumerate(rs):
            if i==0 or r.time-rs[i-1].time>30000:n+=1
            r.train=session+'_'+k+'_'+str(n)
    split=defaultdict(list)
    for r in rows:split[r.train].append(r)
    return split
def model_range(x):
    lo,hi=controls.interval(np.asarray(x))
    return [lo,hi,max(0,(lo-hi)/2)]
def traininfo(trains):
    lines=[]
    for name,rs in trains.items():
        f=[r.f for r in rs]
        code=' '.join(k+'='+str(v) for k,v in sorted(Counter(r.code for r in rs).items()))
        slope=max((max(0,abs(x.f-y.f)-1)*1000/(y.time-x.time) for x,y in combinations(rs,2)),default=0.)
        lines.append([name,rs[0].utc,rs[-1].utc,len(rs),code,min(f),max(f),np.mean(f),np.median(f),
            *model_range(f),slope,' '.join(str(q) for q in f)])
    save('trains','train t1 t2 n counts low high mean median lower upper extra_hz slope_min_hzs sequence',lines)
    return lines
def pairs(rows):
    out=[]
    for i,x in enumerate(rows):
        for y in rows[i+1:]:
            dt=y.time-x.time
            if dt>10000:break
            if x.session!=y.session: continue
            cut='tie' if dt==0 else 'sub1' if dt<1000 else '1to6' if dt<6000 else '6to10'
            diff=y.f-x.f
            rel='same_code' if x.key==y.key and x.code==y.code else 'same' if x.key==y.key else 'other'
            out.append(SimpleNamespace(x=x,y=y,ms=dt,cut=cut,d=diff,kind=x.kind+y.kind,rel=rel))
    return out
def listing(ps):
    lines=[]
    for p in ps:
        x,y=p.x,p.y
        lines.append([x.id,y.id,x.session,x.utc,y.utc,x.key,y.key,x.code,y.code,p.kind,p.cut,p.rel,p.ms,x.f,y.f,p.d,abs(p.d),
                      (x.f+y.f)/2,*model_range([x.f,y.f]),max(0,abs(p.d)-1)*1000/p.ms if p.ms else None])
    save('pairs','i j phase t1 t2 channel1 channel2 code1 code2 kind lag relation ms first second delta abs_delta pair_mean lo_if_equal hi_if_equal extra_if_equal min_slope',lines)
def disjoint(ps):
    m=-1
    for p in sorted(ps,key=lambda p:(p.y.time,p.x.time)):
        if p.x.time>m:
            yield p
            m=p.y.time
def summarize(tag,ps):
    if not ps:return [tag,0,0]+[None]*14
    D=np.array([p.d for p in ps])
    Z=np.abs(D)
    best=min(ps,key=lambda p:abs(p.ms-8027))
    route=' '.join(str(p.x.id)+'-'+str(p.y.id) for p in disjoint(ps))
    return [tag,len(ps),len(route.split()),sum(D==0),min(D),max(D),D.mean(),Z.mean(),np.median(Z),max(Z),
            sum(Z>1),best.x.id,best.y.id,best.ms,best.d,route,' '.join(str(k)+'='+str(v) for k,v in sorted(Counter(D).items()))]
def summary(rows,trains,ps):
    keep={r.id for rs in trains.values() for i,r in enumerate(rs) if not i or r.f!=rs[i-1].f}
    kinds=sorted({p.kind for p in ps})
    vals=[]
    for sample in ['pre','after1','after6','move','flight']:
        for variant in ['all','withoutSubseq','thin']:
            a=[p for p in ps if p.x.session==('pre' if sample.startswith('after') else sample)
               and p.x.time>=dict(after1=60000,after6=360000).get(sample,0)
               and (variant!='thin' or p.x.id in keep and p.y.id in keep)
               and (variant!='withoutSubseq' or 'Subseq' not in (p.x.code,p.y.code))]
            for cut in ['tie','sub1','1to6','6to10']:
                for kind in kinds:
                    u=[p for p in a if p.kind==kind and p.cut==cut]
                    for rel in ['same_code','same','other']:
                        v=[p for p in u if p.rel==rel or rel=='same' and p.rel=='same_code']
                        if not v and not (kind=='RR' and cut=='6to10'):continue
                        vals.append(summarize('/'.join([sample,variant,cut,kind,rel]),v))
    save('summaries','sample n disjoint ties min max avg avg_absolute median_absolute max_absolute abs_gt1 nearest_i nearest_j nearest_ms nearest_delta disjoint_ids histogram',vals)
    for s in vals:
        if 'all/6to10/RR' in s[0] or s[0] in ('pre/all/sub1/RR/same_code','pre/thin/6to10/RR/same','after1/thin/6to10/RR/same'):
            print(*s)
    for stop in [1651000,1657000,1800000,2503000]:
        data=[r for r in rows if r.time<stop]
        a=[r for r in data if r.kind=='R']
        cand=[p for p in ps if p.y.time<stop and p.kind=='RR' and p.cut=='6to10']
        print('cutoff seconds',stop/1000,'n',len(data),'R',len(a),'same-channel near pairs',sum(p.rel!='other' for p in cand),'other-channel near pairs',sum(p.rel=='other' for p in cand))
    Q=[p for p in ps if p.x.channel.startswith('IOR-R600-') and p.y.channel.startswith('IOR-R1200-') and p.cut=='6to10']
    assert len(Q)==2 and all(p.x.code=='0x10' and p.y.code=='0x15' for p in Q)
    print('R600 to R1200 near pairs',[(p.x.utc,p.y.utc,p.ms,p.d) for p in Q])
    assert not any(r.session=='pre' and r.unit=='10' and r.kind=='R' for r in rows)
def serial(trains):
    rng=np.random.default_rng(60710)
    for sample,time in [('R',0),('R',60),('R',360),('T',0)]:
        obs=n=0
        sim=np.zeros(8192,dtype=int)
        for rs in trains.values():
            if rs[0].kind!=sample or rs[0].session!='pre' or rs[0].time<time*1000:continue
            x=np.array([r.f for r in rs])
            n+=len(x)-1
            obs+=np.sum(np.diff(x)==0)
            draw=rng.permuted(np.tile(x,(len(sim),1)),axis=1)
            sim+=(np.diff(draw,axis=1)==0).sum(1)
        print('adjacent equal',sample,time,obs,'/',n,'within-train shuffle expected',round(sim.mean(),4),'as many',np.sum(sim>=obs),len(sim))
def validation(rows):
    r=[x for x in rows if x.kind=='R' and x.time<1800000]
    trials=[x for x in r if x.time<60000 or x.time>=9*60000]
    # Table 3, nearest-second timestamps and BTO, including duplicate seconds.
    target=[(13,14820),(17,14740),(18,14780),(18,14820),(23,14740),(23,14820),(32,14820),
            (577,14840),(587,14840),(664,14840),(673,14860),(1679,14920),(1696,14860),
            (1757,14860),(1782,14920),(1790,14940),(1792,14920)]
    assert [(round(x.time/1000),int(x.bto)) for x in trials]==target
    print('Table 3 matches printed 17 by BTO and time. Additional R channel epochs',len(r)-17)
    for time,hz in [('16:00:32.406',85),('16:01:20.906',87),('16:01:28.906',86),
                    ('16:06:46.416',90),('16:06:46.906',86),('16:06:47.406',88)]:
        assert [x.f for x in rows if x.utc==time]==[hz]
    print('16:30 example prior R records',[(x.utc,x.f,x.key) for x in r[-4:]])
    for tag,q in groupby([x for x in rows if x.kind=='C'],key=lambda x:x.utc[:2]):
        f=[x.f for x in q]
        print('Table 6 calls',tag,len(f),min(f),max(f),round(np.mean(f),5))
if __name__=='__main__':
    rows=read()
    trains=group(rows)
    validation(rows)
    traininfo(trains)
    p=pairs(rows)
    listing(p)
    summary(rows,trains,p)
    serial(trains)
