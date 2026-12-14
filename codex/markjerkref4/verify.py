from run import *
from fractions import Fraction as F
g=F('9.80665')
cap=3*g/2
low=-7*g/2
feet=F('0.3048')
def rat(x):return F(str(round(float(x),11)))
def propagate(h,v,a,b,d):
    return h+d*v+d*d*(2*a+b)/6,v+d*(a+b)/2
def witness(x,H,E,J,m):
    d=F(1,m)
    y=x[:-1].reshape(-1,3)
    a=[rat(q) for q in y[:,2]]
    def target(k):return min(H[k]+E,max(H[k]-E,rat(y[k*m,0])))
    h,v=target(0),rat(y[0,1])
    out=[(h,v,a[0])]
    for k in range(len(H)-1):
        u,w=h,v
        for i in range(k*m,(k+1)*m):u,w=propagate(u,w,a[i],a[i+1],d)
        c=(target(k+1)-u)*2*m
        a[k*m+m//4]+=c
        a[k*m+3*m//4]-=c
        for i in range(k*m,(k+1)*m):
            assert low<=a[i]<=cap and abs(a[i+1]-a[i])<=J*d,(J,E,k,i,float(c))
            h,v=propagate(h,v,a[i],a[i+1],d)
            out.append((h,v,a[i+1]))
        assert abs(h-H[k+1])<=E and h==target(k+1)
    assert low<=a[-1]<=cap
    return out
def stop(y,J):
    h,v,a=y
    assert v<0 and a>0
    h,v=propagate(h,v,a,a,1)
    assert v<0
    t=(cap-a)/J
    x,u=propagate(h,v,a,cap,t)
    if u<=0:return x-u*u/(2*cap)
    p,q=F(0),t
    for _ in range(48):
        r=(p+q)/2
        if v+a*r+J*r*r/2<0:p=r
        else:q=r
    x,u=propagate(h,v,a,a+J*p,p)
    assert u<=0 and -u*(q-p)<F(1,10**15)
    return x+u*(q-p)
def upper(model,ref,t,H,E,J):
    # Fixed-time tangent majorizes true stopping minimum. Round J and all limits
    # explicitly as rationals and bound the stationarity residual on a wide box.
    d=F(1,model.m);r=max(t-1-(cap-ref)/J,0)
    grad=[F(1),t,(t*t-r*r)/2]
    c0=ref*t*t/2+J*((t-1)**3-r**3)/6-ref*grad[-1]
    assert t>1
    D=model.D
    c=np.zeros(D);c[-4:-1]=-np.asarray(grad,dtype=float)
    a=coo_matrix((model.vals,(model.rows,model.cols)),shape=(len(model.rhs),D)).tocsr()
    lp=linprog(c,A_ub=a,b_ub=model.rhs,bounds=model.bounds,method='highs')
    assert lp.success
    target=[F(0)]*D;target[-4:-1]=grad
    total=c0
    rhs=[]
    for k in range(2):
        rhs+=[J*d]+[J*d*d*(1+z*z)/4 for z in [F(-1),F(-1,2),F(0),F(1,2),F(1)]]+[F(321,10000)*J*d**3]
    assert len(model.rhs)==len(rhs)*model.n
    assert all(abs(model.rhs[i]-float(rhs[i%14])) < 0.000026*float(J*d**3)+1e-15 for i in range(len(model.rhs)))
    for i,mul in enumerate(lp.ineqlin.marginals):
        l=max(-rat(mul),0)
        if not l:continue
        total+=l*rhs[i%14]
        for p in range(a.indptr[i],a.indptr[i+1]):
            q=F(float(a.data[p])).limit_denominator(10**7)
            assert abs(float(q)-a.data[p])<1e-15
            target[a.indices[p]]-=l*q
    for k,s in enumerate(target):
        if k%3==2:total+=s*(cap if s>0 else low)
        elif k%3==0 and k%(3*model.m)==0 and k<D-1:
            total+=s*H[k//(3*model.m)]+abs(s)*E
        else:total+=abs(s)*10000
    return total
def check():
    h=read()
    H=[feet*round(val/FT) for val in h]
    rows=[];paths=[]
    for rounded in [False,True]:
        for j in JLIST[:7]+([2.18,2.19] if rounded else [2.96,2.97]):
            m=32 if j in [2.96,2.97] else 16
            J=rat(j);E=feet/2 if rounded else F(0)
            inner=Model(h,max(float(E)-1e-6,0.),j-.0001,m,False)
            x,b,t,it=inner.best(inner.solve([-1,0,0]),1)
            path=witness(x,H,E,J,m)
            b1=stop(path[-1],J)
            adverse=witness(inner.solve([1,0,0]),H,E,J,m)
            b2=stop(adverse[-1],J)
            om=Model(h,float(E),j,m,True)
            z,_,t,_=copy.deepcopy(om).best(om.solve([-1,0,0]),1)
            ub=upper(om,rat(z[-2]),rat(t),H,E,J)
            assert b2<b1<=ub and ub-b1<F(1,10),(j,float(ub),float(b1))
            for label,p in [('high',path),('adverse',adverse)]:
                for k,(r,s,a) in enumerate(p):
                    paths.append(dict(rounded=rounded,J=j,path=label,m=m,k=k,h=str(r),v=str(s),a=str(a)))
            rows.append(dict(rounded=rounded,J=j,m=m,lower_bound_m=int(b1*10**6//1)/1e6,
                upper_bound_m=-int(-ub*10**6//1)/1e6,adverse_m=float(b2)))
    save('cert.csv',rows);save('rational.csv',paths)
    print('checked',len(rows),'pairs of exact trajectories and upper bounds')
if __name__=='__main__':check()
