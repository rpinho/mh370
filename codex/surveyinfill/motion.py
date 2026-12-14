"""Adversarial tests of surface ship inference. Never infer AUV paths."""
from report import *
def metrics(rows,step):
    seg=[]
    for (t,a,_),(u,b,_) in zip(rows,rows[1:]):
        h=(u-t).total_seconds()/3600
        if h!=step: continue
        sp=dist(a,b)/h/1.852
        if sp>20:continue
        D=dist(Q,a)+dist(Q,b)
        seg.append((t,u,a,b,h,sp,D))
    for v in (2,3,5):
        near=min((dist(Q,a),t)for t,a,s in rows if isinstance(s,(float,int)) and s<=v)
        d,t=min((minseg(Q,a,b)[0],t) for t,u,a,b,h,sp,D in seg if sp<=v)
        print('slow',v,'fix',round(near[0],3),near[1],'segment',round(d,3),t)
    m,t=min((D/(h*1.852),t)for t,u,a,b,h,sp,D in seg)
    print('lowest ship speed allowing exact visit', round(m,3), t)
    for v in [11,15,20]:
        valid=[s for s in seg if s[5]<=v]
        d,t=min((max(0,(D-v*1.852*h)/2),t)for t,u,a,b,h,sp,D in valid)
        print('v',v,'invalid',len(seg)-len(valid),'conditional floor km',round(d,3),t)
    if rows[0][0].date().isoformat()=='2025-02-08':
        t,u,a,b,h,sp,D=next(s for s in seg if str(s[0])=='2025-02-24 21:00:00')
        print('crossing hour',a,b, 'direct kt',round(sp,3),'via site kt',round(D/h/1.852,3))
        witnesses=[]
        for displacement in (0,1,2,3,4,5,-1,-2,-3,-4,-5):
            mid=G.fwd(*Q,0,displacement*1000)[:2]
            speed=(dist(a,mid)+dist(b,mid))/h/1.852
            clearance=min(minseg(Q,a,mid)[0], minseg(Q,b,mid)[0])
            witnesses.append((round(speed,3),round(clearance,3)))
        print('crossing hour detour kt, km north then south',witnesses)
        assert witnesses[0][1]==0 and sp<10.1<D/h/1.852<11
        assert any(v<=11 and d>=3 for v,d in witnesses)
def guards():
    # Numeric markers, missing speeds and short rows occur in the actual feeds.
    assert any(s==None for _,_,s in js('phase1'))
    assert any(s=='-' for _,_,s in js('phase1'))
    from random import Random
    r=Random(47281)
    for _ in range(4096):
        p=(r.uniform(87,97),r.uniform(-39,-31))
        t1,t2=[r.uniform(.1,.45)for _ in range(2)]
        v=r.uniform(2,20)
        a=G.fwd(*p,r.uniform(-180,180),v*1852*t1)[:2]
        b=G.fwd(*p,r.uniform(-180,180),v*1852*t2)[:2]
        assert (dist(p,a)+dist(p,b))<v*1.852
        false=G.fwd(*p,r.uniform(-180,180),50000)[:2]
        assert (dist(false,a)+dist(false,b))>v*1.852
    print('4096 via-site injections, 4096 displaced controls')
if __name__=='__main__':
    guards()
    for f in 'sc2','phase1','phase2','phase3','tracking':
        print(f);metrics(js(f),.5 if f=='tracking' else 1)
