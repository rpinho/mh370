"""Clock, local calibration, smooth bridge RK4 and cross-implementation checks."""
from early import *
def seconds(t):
    h,m,s=map(float,t.split(':'));return h*3600+m*60+s
def calibrate():
    raw=read('early_log')
    assert len(raw)==13
    assert len(M)==sum(r['continue_flag']=='0' for r in raw)
    for a1,b1 in zip(M,[r for r in raw if r['continue_flag']=='0']):
        assert a1['clock']==b1['t'] and a1['raw_us']==b1['bto'] and a1['freq_Hz']==b1['bfo']
        assert abs(seconds(a1['clock'])-seconds('18:22:12')-float(a1['seconds']))<1.e-6
    def offsets(dataset):
        rows=[r for r in dataset if r['continue_flag']=='0']
        rdata=[(seconds(r['t']),float(r['bto'])) for r in rows if r['ch']=='R1200']
        out=[]
        for r in rows:
            if r['ch']!='T1200':continue
            t=seconds(r['t'])
            l,lo=max(a1 for a1 in rdata if a1[0]<t)
            u,hi=min(a1 for a1 in rdata if a1[0]>t)
            out.append(dict(t=r['t'],before_s=t-l,after_s=u-t,
                offset_us=lo+(hi-lo)*(t-l)/(u-l)-float(r['bto'])))
        return out
    pairs=offsets(read('tarmac'));z=np.array([r['offset_us'] for r in pairs])
    test=offsets(raw)
    print('Predeparture interpolation control',len(pairs),np.mean(z),np.median(z),min(z),max(z))
    print('Contemporaneous T burst',test)
    save('pairs',pairs+test)
def independent():
    # Direct separately coded rate integration and alternate altitude schedule.
    rows=[]
    for config in read('geometry'):
        h=float(config['height']);duration=float(config['seconds']);q=float(config['middle_course'])
        for climb in [False,True]:
            if climb and h!=heights[0]:continue
            def blend(x):return np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
            def height(t):return h+(heights[1]-h)*blend(t/354) if climb else h
            def rate(t,p):
                b=np.radians(285+(q-285)*blend(t/duration)+(296-q)*blend((t-354+duration)/duration))
                v=516.
                for x,y in [(0,duration),(duration,354-duration),(354-duration,354)]:
                    v-=(y-x)*18/354*blend((t-x)/(y-x))
                lat=np.radians(p[1]);s=1-e2*np.sin(lat)**2
                return np.degrees([v*k*np.sin(b)/(a/np.sqrt(s)+height(t))/np.cos(lat),
                                   v*k*np.cos(b)/(a*(1-e2)/s**1.5+height(t))])
            t=0.;p=np.array(rad)
            out=[]
            for target in sorted([354.,*clock]):
                steps=int(np.ceil(target-t));d=(target-t)/steps
                for j in range(steps):
                    aa=rate(t,p);bb=rate(t+d/2,p+d*aa/2);cc=rate(t+d/2,p+d*bb/2);dd=rate(t+d,p+d*cc)
                    p=p+d*(aa+2*bb+2*cc+dd)/6;t+=d
                if target==354:miss=length(diff(*p,proxy))*1852
                else:out.append(p)
            errs=bto(np.array(out).T,np.array([height(t) for t in clock]))-obs
            if not climb:
                assert max(abs(errs-[float(config[f't{j}']) for j in range(8)]))<.001
                assert miss<.1
            test=errs.copy();test[1]-=37.5
            score=lambda u:max(abs(u[R]/width[R]))
            rows.append(dict(h=h,climb=climb,miss_m=miss,R_max=score(errs),plus20=score(errs+20),
                minus20=score(errs-20),clock_variant=score(test),T=errs[6],**{'t'+str(j):v for j,v in enumerate(errs)}))
    save('stress',rows)
    from straight import straight
    for h in heights:
        for b in [270,285,310,340]:
            for v in [440.,550.]:
                r,d=straight(np.array([b]),np.array([v]),h)
                q,z,_=Path(.25)(np.repeat(float(b),6),np.repeat(v,6),h,[0.,0.])
                assert np.max(abs(q-r[0]))<.01 and abs(length(z)-d[0])<.001
    print('PASS')
if __name__=='__main__':calibrate();independent()
