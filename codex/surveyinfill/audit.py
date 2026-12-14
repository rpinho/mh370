from four import *
def quantize():
    for k in 'sc1','sc2','sc3','sc4','tracking','phase1','phase2','phase3':
        Z=js(k)
        xy=np.array([((x+180)/360,.5-np.arcsinh(np.tan(np.radians(y)))/2/np.pi) for t,(x,y),_ in Z])
        def count(t):
            q=t*2**17
            return np.sum(np.max(np.abs(q-np.rint(q)),axis=1)<.0025)
        n=count(xy)
        print('Mercator integer-grid matches',k,n,len(xy))
        if k.startswith('sc'):assert n==len(xy)
        else:assert n==0
    rng=np.random.default_rng(1741)
    r=rng.integers(40000,110000,(5000,2))/2**17
    assert count(r)==5000 and count(r+.25/2**17)==0
    q=sites['C6'];print('Approx grid width km',round(dist(q,(q[0]+360/2**17,q[1])),4))
    for t,a,v in js('sc2'):
        if str(t)[:13] in ('2018-02-25 06','2018-02-25 07'):
            print('Nearby C5,C6',t,a,v,round(dist(a,sites['C5']),3),round(dist(a,sites['C6']),3))
def boundaries():
    shapes=decode('areas3')['areas']
    for name,q in {'Q':Q,**sites}.items():
        print(name,'km from GA 2022 review center',round(dist((95.3,-33.177),q),3))
        ins=[]
        for k in ['ATSB','OI2018']:
            a=shapes[k][2]
            assert ray(q,a)==wind(q,a)
            ins.append(ray(q,a))
            segments=[(between(q,x,y)[0],x,y)for x,y in zip(a,a[1:]+a[:1])]
            low=min(segments)[0]
            d=min(minseg(q,x,y)[0]for v,x,y in segments if v<=low+1)
            print(name,k,'inside',ins[-1],round(d,3))
        assert (ins[1] and not ins[0])==(name=='Q')
def via():
    for f in ['phase1','phase2','phase3','tracking']:
        rows=js(f)
        seg=[(a,b,t,(u-t).total_seconds()/3600)for(t,a,_),(u,b,_) in zip(rows,rows[1:])]
        maxv=max(dist(a,b)/1.852/h for a,b,t,h in seg)
        assert maxv<15
        print(f,'highest interfix kt',round(maxv,3))
        for name,q in sites.items():
            best=min(((dist(q,a)+dist(q,b))/1.852/h,str(t))for a,b,t,h in seg)
            print(name,'via visit minimum kt',round(best[0],3),best[1], '15kt floor km',round(min((dist(q,a)+dist(q,b)-15*1.852*h)/2 for a,b,t,h in seg),3))
if __name__=='__main__':
    quantize();boundaries();via()
