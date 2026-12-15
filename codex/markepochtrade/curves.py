from project import *
def integrate(h,v,a,b,d):
    return h+d*v+d*d*(2*a+b)/6,v+d*(a+b)/2
def endpoint(h,v,acc,d):
    for a,b in zip(acc,acc[1:]):h,v=integrate(h,v,a,b,d)
    return h,v
def create(label,m=64):
    best=min([r for r in csv.DictReader(open('scan.csv')) if r['label']==label and r['mesh']=='32'],
             key=lambda r:float(r['approx_delta']))
    t=Q(best['t'])
    pred,y=mesh(m,cases[label])(float(t))
    data=[[Q(str(round(float(a),12))) for a in row] for row in y]
    for i,p in enumerate(data):
        if i%m==0:
            p[0]+=H[303]-70*(298+i//m-303)
            p[1]-=70
            if label=='exact':p[0]=H[298+i//m]
    out=[];d=Q(1,m)
    for i in range(19):
        h,v,_=data[m*i]
        h1,v1,_=data[m*(i+1)]
        acc=[r[2] for r in data[m*i:m*(i+1)+1]]
        hx,vx=endpoint(h,v,acc,d)
        # Two triangle basis functions, each integral d, centered at 1/4 and 3/4 s.
        u,w=m*(h1-hx),m*(v1-vx)
        acc[m//4]+=2*u-w/2;acc[3*m//4]+=3*w/2-2*u
        for k,(a,b) in enumerate(zip(acc,acc[1:])):
            out.append([298+i+k*d,h,v,a])
            h,v=integrate(h,v,a,b,d)
        assert h==h1 and v==v1
    out.append([Q(317)]+data[-1])
    with open(label+'.csv','w') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(['time','height','velocity','accel']);w.writerows(out)
    return t
def state(data,t):
    for (l,h,v,a),(r,_,_,b) in zip(data,data[1:]):
        if l<=t<=r:
            x=t-l
            j=(b-a)/(r-l)
            return h+v*x+a*x*x/2+j*x**3/6, v+a*x+j*x*x/2
    raise ValueError
def verify_motion(label,t):
    data=[list(map(Q,row)) for row in list(csv.reader(open(label+'.csv')))[1:]]
    assert Q(303)<=t<=304
    assert data[0][0]==298 and data[-1][0]==317
    peak=Q(0)
    for (l,h,v,a),(r,h1,v1,b) in zip(data,data[1:]):
        d=r-l
        assert d>0 and max(abs(a),abs(b))<=6
        peak=max(peak,abs(b-a)/d)
        assert peak<=J
        assert (v1-v)*2==(a+b)*d
        # Hermite integration, velocity quadratic over each interval
        assert h1-h==d*(v+v1)/2+(a-b)*d*d/12
    targets={x:h for x,h,v,a in data}
    diff=max(abs(targets[i]-H[i]) for i in H)
    assert diff<=cases[label]
    print(label,'t',float(t),'height discrepancy ft',round(float(diff/Q('.3048')),8),'peak J',round(float(peak),8))
    return [state(data,t+k*delay) for k in range(2)]
def intervals(t,hv):
    out={mode:[] for mode in ['chart','surface','altitude']};times={}
    for j,(h,v) in enumerate(hv):
        h,v=arb(h),arb(v)
        q=t+j*delay;i=int(q)
        y=arb(q-i)
        X,up,bases=frames(i,y,h)
        ve,vn=drate(i,y)
        for mode,(e,n) in bases.items():
            out[mode].append([])
            hor=add(mul(ve,e),mul(vn,n))
            for ep in ['hermite','linear']:
                z,c=radio(X,up,[R(0)]*3,h,j,ep)
                p,_=satellite(R('-30.584')+R('8.027')*j,ep)
                az=R('64.5')*R.pi()/180
                ideal=mul(42164000,[az.cos(),az.sin(),R(0)])
                diff=sub(unit(sub(p,add(X,mul(h,up)))),unit(sub(ideal,X)))
                out[mode][j].append(z+c*v+R(1646652500)/299792458*dot(diff,hor))
                g=[R(-2368800),R(4881100),R(-3342000)]
                times[j,ep]=(norm(sub(p,add(X,mul(h,up))))+norm(sub(p,g)))*2000000/299792458-495679
    for ep in ['hermite','linear']:
        for p,q,a,b in [(18400,18380,63,43),(18422,18387,94,30)]:
            x=(times[0,ep]-p)/a;y=(times[1,ep]-q)/b
            assert abs(x)<1 and abs(y)<1 and abs((b*x+a*y)/R(a*a+b*b).sqrt())<1
    return out
def evaluate(label,t):
    hv=verify_motion(label,t)
    out=intervals(t,hv)
    result={}
    for mode,(u,v) in out.items():
        contrast=min(map(round_down,u))-max(map(round_up,v))
        extra=Q(138)-contrast+Q('0.0005')
        shift=26-max(map(round_up,v))-Q('0.00025')
        assert 17<=shift<=130 and extra>=0
        errs=[182-arb(shift+extra)-f for f in u]+[-2-arb(shift)-f for f in v]
        assert all(-28<e and e<18 for e in errs)
        result[mode]=dict(t=str(t),extra=str(extra),shift=str(shift))
        print(label,mode,'δ ≤',round(float(extra),9),'shift',round(float(shift),9))
    return result
if __name__=='__main__':
    if '--build' in sys.argv:
        ts={k:str(create(k)) for k in cases}
        Path('epochs.json').write_text(json.dumps(ts,indent=2)+'\n')
    ts=json.loads(Path('epochs.json').read_text())
    fits={k:evaluate(k,Q(ts[k])) for k in cases}
    if '--build' in sys.argv:Path('fits.json').write_text(json.dumps(fits,indent=2)+'\n')
    assert fits==json.loads(Path('fits.json').read_text())
