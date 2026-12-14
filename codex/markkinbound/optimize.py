from kernel import *
import numpy as np
from scipy.sparse import coo_matrix
from scipy.optimize import linprog
def rat(x):return Q(str(round(float(x),11)))
def fix(C,L,M):
    # Correct the three annihilation equalities via quadratic Lagrange weights.
    u,v,w=moments(C,L,M)
    for a,b,c in [(300,308,315),(308,315,300),(315,300,308)]:
        L[a]-=(2*w-(b+c)*v+b*c*u)/((a-b)*(a-c))
    assert moments(C,L,M)==[0,0,0]
def solve(H,cap,E,ep1,ep2,m):
    D,C=frequencies(cap,ep1,ep2)
    nodes=sorted(set(Q(k,m) for k in range(298*m,317*m+1))|set(T))
    n=len(nodes)
    eq=[];le=[];rhs=[]
    eqid=0
    kw=[(None,None),(None,None),(-cap,cap) if cap else (None,None)]*n+[(0,None)]
    for k,t in enumerate(nodes):
        if t.denominator==1:
            h=float(H[int(t)]-H[303]+70*(t-303))
            e=float(Q(E)*Q('0.3048'))
            kw[k*3]=(h-e,h+e)
        if k+1==n:break
        d=float(nodes[k+1]-t)
        for row in [(-1,-d,-d*d/3,1,0,-d*d/6),(0,-1,-d/2,0,1,-d/2)]:
            eq.extend((eqid,3*k+i,100*x) for i,x in enumerate(row) if x)
            eqid+=1
        for s in [-1,1]:
            le.extend([(len(rhs),3*k+2,s),(len(rhs),3*k+5,-s),(len(rhs),3*n,-d)])
            rhs.append(0)
    for t,c in zip(T,C):le.append((len(rhs),3*nodes.index(t)+1,-float(c)))
    rhs.append(-float(D+70*sum(C)))
    def mat(v,nr):
        i,j,x=zip(*v);return coo_matrix((x,(i,j)),shape=(nr,len(kw))).tocsr()
    cost=np.zeros(len(kw));cost[-1]=1.
    r=linprog(cost,A_ub=mat(le,len(rhs)),b_ub=rhs,A_eq=mat(eq,eqid),b_eq=np.zeros(eqid),
              bounds=kw,method='highs-ds',options={'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9})
    assert r.success,(cap,E,r.message)
    w=(r.lower.marginals+r.upper.marginals)/r.ineqlin.marginals[-1]
    assert r.ineqlin.marginals[-1]<0
    L={t:rat(w[nodes.index(t)*3]) for t in epochs}
    M={t:rat(w[k*3+2]) for k,t in enumerate(nodes) if abs(w[k*3+2])>1e-11}
    fix(C,L,M)
    rec=dict(cap=cap,ep1=ep1,ep2=ep2,halfwidth=E,mesh=m,
        heights={str(t):str(w) for t,w in L.items()},accels={str(t):str(w) for t,w in M.items()})
    low,b,k=check(rec,H)
    rec['lower']=str(low*100000//1/1e5)
    return rec,dict(cap=cap,ep1=ep1,ep2=ep2,halfwidth=E,mesh=m,dual_a=len(M),
        lp=round(r.fun,7),required=round(float(D),8),constant=round(float(b),8),
        area=round(float(k),9),lower=rec['lower'])
if __name__=='__main__':
    rows=[];ds=[]
    H=heights()
    for cap in [6,8,0]:
        for E in ['0','0.499','0.5']:
            for ep1,ep2 in [('linear','linear'),('hermite','hermite'),('hermite','linear'),('linear','hermite')]:
                for m in ([16,64,256] if cap==6 and (ep1,ep2)==('hermite','linear') else [16,64]):
                    r,s=solve(H,cap,E,ep1,ep2,m);ds.append(r);rows.append(s)
    with open('bounds.csv','w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader();w.writerows(rows)
    Path('duals.json').write_text(json.dumps(ds,indent=2)+'\n')
    print(len(rows),'dual certificates')
