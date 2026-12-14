from certify import *
from sweep import cost, direct
def roll(times,initial,jerks):
    p=[initial]
    for l,r,w in zip(times,times[1:],jerks[1:]):
        h,v,a,j=p[-1];d=r-l
        p.append([h+v*d+a*d*d/2+(3*j+w)*d**3/24,v+a*d+(2*j+w)*d*d/6,a+(j+w)*d/2,w])
    return p
def repair(label,t,width):
    m=64
    sol,y=cost(float(t),width,m)
    knots=sorted(set(Q(i,m) for i in range(298*m,317*m+1))|{t,t+delay})
    assert np.max(abs(y[:,0]-np.array(knots,dtype=float)))<1e-12
    states=[[Q(str(round(float(u),12))) for u in row[1:]] for row in y]
    if width==0:
        for i in H:states[knots.index(i)][0]=H[i]
    path=[states[0]]
    for i in range(298,317):
        lo,hi=knots.index(i),knots.index(i+1)
        times=knots[lo:hi+1]
        j=[w[3] for w in states[lo:hi+1]]
        z=roll(times,path[-1],j)[-1]
        delta=[a-b for a,b in zip(states[hi][:3],z[:3])]
        # Symmetric triangular basis functions at exactly spaced interior knots.
        centers=[times.index(i+Q(u,8)) for u in (1,4,7)]
        # If near an extra epoch knot use a neighboring center instead.
        for k,c in enumerate(centers):
            if not (times[c]-times[c-1]==times[c+1]-times[c]==Q(1,m)):centers[k]+=3
        L=[[Q(0)]*3+[a] for a in delta]
        for k,c in enumerate(centers):
            u=[Q(0)]*len(times);u[c]=1
            for b,d in enumerate(roll(times,[Q(0)]*4,u)[-1][:3]):L[b][k]=d
        for k in range(3):
            L[k]=[a/L[k][k] for a in L[k]]
            for u in range(3):
                if k!=u:L[u]=[x-L[u][k]*z for x,z in zip(L[u],L[k])]
        for c,row in zip(centers,L):j[c]+=row[-1]
        path.extend(roll(times,path[-1],j)[1:])
        assert path[-1]==states[hi]
    with open(label+'.csv','w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['t','height','v','a','j'])
        for x,z in zip(knots,path):w.writerow([x]+z)
    return Q(str(round(sol['warm'],9)))
def verifyWitness(label,t,bias):
    E,J=cases[label]
    assert 17<=bias<=130 and Q(303)<=t<=304
    z=[[Q(x) for x in row] for row in list(csv.reader(open(label+'.csv')))[1:]]
    assert z[0][0]==298 and z[-1][0]==317
    cap=peak=snap=Q(0)
    # Independent quartic verification by Simpson integration of acceleration,
    # and twice-integrated acceleration using weight (r−s).
    for (l,h,v,a,j),(r,H1,V,A,W) in zip(z,z[1:]):
        d=r-l
        assert d>0
        mid=a+(3*j+W)*d/8
        assert A-a==d*(j+W)/2
        assert V-v==d*(a+4*mid+A)/6
        assert H1-h-v*d==d*d*(a+2*mid)/6
        cap=max(cap,abs(a),abs(A),abs(a+j*d/2))
        peak=max(peak,abs(j),abs(W))
        snap=max(snap,abs(W-j)/d)
    assert cap<=6 and J<peak<{'exact':Q(8),'rounded':Q('4.453')}[label]
    vals={x[0]:x[1:] for x in z}
    assert all(abs(vals[i][0]-H[i])<=E for i in H)
    T=[t,t+delay]
    freq,timing=direct(float(t),*[np.array([float(vals[x][k]) for x in T]) for k in (0,1)])
    assert timing<1
    limits=[]
    times={}
    for k,x in enumerate(T):
        i=int(x)
        X,up,hor,_,_=projection(H0,end,i,arb(x-i))
        h,v=map(arb,vals[x][:2])
        for l,ep in enumerate(['hermite','linear']):
            b,c=radio(X,up,hor,h,k,ep)
            pred=b+c*v
            err=([182,-2][k]-[6,0][k])-arb(bias)-pred
            assert -28<err and err<18 and pred.contains(float(freq[l,k]))
            limits.extend([round_down(err+28),round_down(18-err)])
            S,_=satellite(R('-30.584')+k*R('8.027'),ep)
            g=[R(-2368800),R(4881100),R(-3342000)]
            times[l,k]=(norm(sub(S,add(X,mul(h,up))))+norm(sub(S,g)))*2000000/299792458-495679
    for l in (0,1):
        for p,q,b,d in [(18400,18380,63,43),(18422,18387,94,30)]:
            a1=(times[l,0]-p)/b;a2=(times[l,1]-q)/d
            assert abs(a1)<1 and abs(a2)<1 and abs((d*a1+b*a2)/R(d*d+b*b).sqrt())<1
    print(label,'t',float(t),'max height error ft',round(max(float(abs(vals[i][0]-H[i])) for i in H)/.3048,9),
          'J',round(float(peak),9),'A upper',round(float(cap),9),'snap',round(float(snap),3),
          'bias',float(bias),'minimum residual slack Hz',round(float(min(limits)),9),'timing',round(timing,7))
if __name__=='__main__':
    if '--build' in sys.argv:
        pairs={}
        for label,t,w in [('exact',Q('303.097'),0),('rounded',Q('303.231'),.4999)]:
            pairs[label]=[str(t),str(repair(label,t,w))]
        Path('bias.json').write_text(json.dumps(pairs,indent=2)+'\n')
    for label,pair in json.loads(Path('bias.json').read_text()).items():
        verifyWitness(label,*map(Q,pair))
