from fractions import Fraction as F
from splice import *
def convert(x):return F(str(float(x)))
def height(ft):return int(round(ft/.3048))*F(381,1250)
def advance(state,j1,dt):
    h,v,a,j=state
    snap=(j1-j)/dt
    return [h+dt*(v+dt*(a+dt*(j+dt*snap/4)/3)/2),v+dt*(a+dt*(j+dt*snap/3)/2),a+dt*(j+dt*snap/2),j1]
def block(t,j,init):
    path=[init]
    for k in range(1,len(j)):
        path.append(advance(path[-1],j[k],t[k]-t[k-1]))
    return path
def solve(cols,y):
    M=[list(row)+[target] for row,target in zip(zip(*cols),y)]
    for i in range(3):
        p=M[i][i]
        assert p
        M[i]=[v/p for v in M[i]]
        for k in range(3):
            if k!=i:M[k]=[x-M[k][i]*z for x,z in zip(M[k],M[i])]
    return [row[-1] for row in M]
def repair(seq,H):
    q=[[convert(x) for x in row] for row in seq]
    t=[u[0] for u in q]
    cuts=[k for k,u in enumerate(t) if u.denominator==1 or u in [F('303.5'),F('311.527')]]
    assert cuts[0]==0 and cuts[-1]==len(q)-1
    for k in cuts:
        if t[k].denominator==1:q[k][1]=height(H[int(t[k])])
    final=[q[0]]
    for l,r in zip(cuts,cuts[1:]):
        times=t[l:r+1]
        j=[u[4] for u in q[l:r+1]]
        n=len(j)
        where=[round((n-1)*i/4) for i in (1,2,3)]
        delta=[u-v for u,v in zip(q[r][1:4],block(times,j,q[l][1:])[-1][:3])]
        cols=[]
        for k in where:
            z=[F(0)]*n;z[k]=F(1)
            cols.append(block(times,z,[F(0)]*4)[-1][:3])
        correction=solve(cols,delta)
        for k,u in zip(where,correction):j[k]+=u
        path=block(times,j,q[l][1:])
        assert path[-1]==q[r][1:]
        for k,u in enumerate(path[1:]):final.append([times[k+1]]+u)
    peak=max(max(abs(p[3]),abs(p[3]+(z[0]-p[0])*p[4]/2),abs(z[3])) for p,z in zip(final,final[1:]))
    jerk=max(abs(z[4]) for z in final)
    snap=max(abs((z[4]-p[4])/(z[0]-p[0])) for p,z in zip(final,final[1:]))
    assert peak<=6 and jerk<F('25.09'),(float(peak),float(jerk))
    differences=np.max(abs(np.array(final,dtype=float)-seq),axis=0)
    summary=dict(start=float(t[0]),end=float(t[-1]),accel_bound=float(peak),jerk=float(jerk),snap=float(snap),
        **{f'delta_{s}':float(u) for s,u in zip(['h','v','a','j'],differences[1:])})
    return final,summary
def envelope(a,d,J):
    # Highest possible equivalent weighted average given starting acceleration.
    excess=max(F(0),a+d*J-6)
    return a+d*J/3-excess**3/(3*d*d*J*J)
def bound(k,H):
    t,h,v,a,j=k
    l=t-int(t);r=1-l
    vals=[2*(height(H[int(t)])-h+l*v)/l**2,2*(height(H[int(t)+1])-h-r*v)/r**2]
    def permits(J,fixed):
        mn,mx=(a,a) if fixed else (F(-6),F(6))
        for side,d in zip(vals,[l,r]):
            # lower rounding of required start, upper rounding of allowed start.
            for sign in [-1,1]:
                y=side*sign
                p,q=F(-6),F(6)
                for _ in range(45):
                    b=(p+q)/2
                    if envelope(b,d,J)<y:p=b
                    else:q=b
                if sign>0:mn=max(mn,p)
                else:mx=min(mx,-p)
        return mn<=mx
    def search(fixed):
        p,q=F(0),F(32)
        assert permits(q,fixed)
        for _ in range(25):
            b=(p+q)/2
            if permits(b,fixed):q=b
            else:p=b
        assert not permits(p,fixed)
        return int(p*10**5)/10**5
    return dict(t=float(t),left_a=float(vals[0]),right_a=float(vals[1]),jerk_by_Taylor=float(3*abs(vals[1]-vals[0])),
        J_lower_free_a=search(False),J_lower_fixed_a=search(True))
def exterior(row):
    return [F(int(row[0])),height(row[1])]+[convert(z) for z in row[2:]]
def outer_checks(ref,base):
    # Degree-seven Hermite completion with rational endpoint jets. Compare
    # sampled derivatives to the prescribed quintic interpolation.
    pts=[exterior(y) for y in ref]
    f=BPoly.from_derivatives(ref[:,0],np.array([u[1:] for u in pts],dtype=float))
    t=np.linspace(0,453,453*64+1)
    for i in range(4):
        e=np.max(abs(f(t,i)-base(t,i)))
        print('outer comparison order',i,'peak difference',e)
        assert e<1e-6
    assert np.isfinite(f(t)).all()
    x=t[(t>=288)&(t<=327)]
    print('baseline on 288–327',np.max(abs(f(x,2))),np.max(abs(f(x,3))))
    print('sampled whole-chart baseline',np.max(abs(f(t,2))),np.max(abs(f(t,3))))
    return pts
def main():
    H,ref,src,base=inputs()
    assert consistency(src).max()<1e-7
    outs=outer_checks(ref,base)
    before=fit(ref[288],src[0],H,32,5.99999)
    after=fit(src[-1],ref[327],H,32,5.99999)
    assert np.max(abs(before[[0,-1]]-[ref[288],src[0]]))<1e-7 and np.max(abs(after[[0,-1]]-[src[-1],ref[327]]))<1e-7
    before[0],before[-1]=ref[288],src[0]
    after[0],after[-1]=src[-1],ref[327]
    segments=[];stats=[]
    for seq in [before,src,after]:
        path,summary=repair(seq,H)
        stats.append(summary)
        segments.append(path)
    left,center,right=segments
    assert outs[288]==left[0] and left[-1]==center[0] and center[-1]==right[0] and right[-1]==outs[327]
    full=outs[:288]+left[:-1]+center[:-1]+right[:-1]+outs[327:]
    assert [r[1] for r in full if r[0].denominator==1]==list(map(height,H))
    save('exact.csv',[dict(zip(['time','h','v','a','j'],map(str,r))) for r in full])
    save('stats.csv',stats)
    save('bounds.csv',[bound(k,H) for k in center if k[0] in (F('303.5'),F('311.527'))])
    print('all 454 integer heights, 4 shared seams, 2 fixed burst jets')
if __name__=='__main__':main()
