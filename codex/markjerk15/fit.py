from physics import *
from scipy.optimize import linprog
from scipy.sparse import coo_matrix
from math import factorial
from functools import lru_cache
LEFT=294
def ref(t):
    return base[299,2]-70*(t-299)
def mesh(n,wide):
    a,b=(298.,317.) if wide else (298.5,316.527)
    ints=np.arange(int(np.ceil(a)),int(np.floor(b))+1)
    # Split integer grid segments at the actual epochs.
    grid=np.unique(np.r_[a,b,times,np.arange(int(np.ceil(n*a)),int(np.floor(n*b))+1)/n,ints])
    return grid,ints
def matrix(rows,n):
    i,j,z=zip(*rows)
    return coo_matrix((z,(i,j)),shape=(max(i)+1,n)).tocsr()
@lru_cache(maxsize=None)
def dynamics(order,n,wide):
    grid,ints=mesh(n,wide)
    cols=len(grid)*(order+1) # final control slot is peak bound
    eq=[]; bounds=[]; sign=[]
    for i,dt in enumerate(np.diff(grid)):
        j=i*(order+1)
        for d in range(order):
            eq.append((order*i+d,j+order+1+d,1.))
            for q in range(d,order+1):
                eq.append((order*i+d,j+q,-dt**(q-d)/factorial(q-d)))
        for s in [1,-1]:
            a=len(sign)
            bounds.extend([(a,j+order,s),(a,cols-1,-1.)])
            sign.append(0)
    return grid,ints,cols,matrix(eq,cols),bounds,sign
def challenge(order,n,wide,width,site,cap,required=132.):
    grid,ints,cols,eq,bounds,sign=dynamics(order,n,wide)
    rows=[]
    for idx,t in zip(np.searchsorted(grid,ints),ints):
        y=base[t,2]-ref(t)
        for s in (1,-1):
            rows.append(([(idx,0,s)],width*.3048+s*y))
    if site:
        c,u,v=coefficients(site)
        i,j=np.searchsorted(grid,times)
        rows.append(([(i,1,-u),(j,1,-v)],c-70*(u+v)-required))
    if cap:
        assert order==3
        for i in range(len(grid)):
            for s in (1,-1):rows.append(([(i,2,s)],cap))
    ub=list(bounds)
    for a,(terms,b) in enumerate(rows,len(sign)):
        ub.extend((a,(order+1)*i+d,w) for i,d,w in terms)
    rhs=sign+[b for _,b in rows]
    opt=np.zeros(cols);opt[-1]=1.
    out=linprog(opt,A_ub=matrix(ub,cols),b_ub=rhs,A_eq=eq*4096,b_eq=np.zeros(eq.shape[0]),
                bounds=(None,None),method='highs-ds',
                options={'dual_feasibility_tolerance':1e-9,'primal_feasibility_tolerance':1e-9})
    if not out.success:
        if out.status==2:return None
        raise RuntimeError(out.message)
    x=out.x.reshape(-1,order+1)
    lower,drift=certificate(grid,ints,order,rows,-out.ineqlin.marginals[len(sign):])
    assert lower<=out.fun+1.e-5
    return grid,ints,x,out.fun,lower,drift

def integral(a,b,c):
    # Integral on [0,1] of |a + b*x + c*x²|, split at real roots.
    roots=[0.,1.]
    if abs(c)<1e-16:
        if abs(b)>1e-16:roots.append(-a/b)
    elif b*b>=4*a*c:
        q=-.5*(b+np.copysign(np.sqrt(b*b-4*a*c),b))
        if q:roots.extend([q/c,a/q])
    points=sorted(t for t in roots if 0<=t<=1)
    vals=[t*(a+t*(b/2.+t*c/3.)) for t in points]
    return sum(abs(y-x) for x,y in zip(vals,vals[1:]))

def certificate(grid,ints,order,rows,multipliers):
    # Combine observation inequalities, leaving a piecewise polynomial
    # sensitivity to the continuous derivative of highest order.
    jets=np.zeros((len(grid),order),dtype=np.longdouble)
    cost=np.longdouble(0.)
    for (terms,rhs),w in zip(rows,multipliers):
        assert w>=-1e-9
        if w<=0:continue
        for i,d,k in terms:jets[i,d]+=np.longdouble(w)*k
        cost+=np.longdouble(w)*rhs
    # The free initial-state polynomial must cancel. Charge any residual
    # to an upper bound from the first r measured heights if L<=1000.
    t=grid-grid[0]
    moments=np.array([sum(np.sum(jets[:,d]*t**(k-d)/factorial(k-d)) for d in range(k+1)) for k in range(order)])
    a=ints[:order]-grid[0]
    invmat=np.linalg.inv(np.stack([a**k/factorial(k) for k in range(order)],axis=1))
    maxstate=abs(invmat)@(abs(base[ints[:order],2]-ref(ints[:order]))+1+1000*a**order/factorial(order))
    drift=np.sum(abs(moments)*maxstate)
    # Integrate backwards. Each jet stores a coefficient applied to y^(d).
    active=np.zeros(order,dtype=np.longdouble);area=0.
    for j in range(len(grid)-1,0,-1):
        step=grid[j]-grid[j-1]
        active+=jets[j]
        a,b=active[-1],active[-2]*step
        c=active[0]*step*step/2 if order==3 else 0.
        amount=integral(a,b,c)
        # When adjacent acceleration multipliers have like signs, redistribute
        # their mass monotonically between consecutive midpoint barriers.
        # Knock out the part of the kernel reachable within those barriers
        # without increasing the total variation of the cap multiplier.
        if order==3 and j>1 and j<len(grid)-1:
            left,right=-jets[j-1,2]/2,jets[j,2]/2
            if left*right<=0 and right!=left and max(b*(right-left),(b+2*c)*(right-left))<=0:
                clipped=(integral(a-left,b,c)+integral(a-right,b,c)-abs(left-right))/2
                amount=min(amount,max(0.,clipped))
        area+=step*amount
        active[-1]=a+b+c
        if order==3:active[1]+=step*active[0]
    if area==0:
        assert -cost-drift<=1.e-7
        return 0.,float(drift)
    return float((-cost-drift)/area),float(drift)
