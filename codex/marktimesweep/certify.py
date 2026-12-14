from envelope import *
import kernel as K
import numpy as np
from scipy.sparse import coo_matrix
from scipy.optimize import linprog
from collections import Counter
cases={'exact':(Q(0),Q('7.97')),'rounded':(Q('0.1524'),Q('4.44'))}
H=K.heights()
def setT(t):
    K.T=(t,t+delay)
    return K.T
def bound(row,t,C,d,J,E):
    # d is a lower bound on the velocity contrast needed at one endpoint.
    setT(t)
    L={int(t):Q(a) for t,a in row['L'].items()}
    M={Q(t):Q(a) for t,a in row['M'].items()}
    assert set(L)==set(H) and all(298<=x<=317 for x in M)
    assert K.moments(C,L,M)==[0,0,0]
    area=K.kernel(C,L,M,row['m'])
    assert isinstance(area,Q) and area>=0
    const=sum(H[x]*w+E*abs(w) for x,w in L.items())+6*sum(map(abs,M.values()))
    return d-const-J*area
def find(t,C,J,E,m):
    T=setT(t)
    nodes=sorted(set(Q(k,m) for k in range(298*m,317*m+1))|set(T))
    n=len(nodes)
    bounds=[(None,None),(None,None),(-6,6)]*n
    eq=[];le=[];rhs=[]
    for i,u in enumerate(nodes):
        if u.denominator==1:
            a=H[u]-H[303]+70*(u-303)
            bounds[i*3]=(float(a-E),float(a+E))
        if i+1==n:break
        d=float(nodes[i+1]-u)
        for k,row in enumerate([(-1,-d,-d*d/3,1,0,-d*d/6),(0,-1,-d/2,0,1,-d/2)]):
            eq.extend((2*i+k,3*i+j,x) for j,x in enumerate(row) if x)
        for s in [-1,1]:
            le.extend([(len(rhs),i*3+2,s),(len(rhs),i*3+5,-s)])
            rhs.append(d*float(J))
    def mat(a):
        r,c,x=zip(*a);return coo_matrix((x,(r,c)),shape=(len(rhs),3*n)).tocsr()
    obj=np.zeros(3*n)
    for u,c in zip(T,C):obj[nodes.index(u)*3+1]=-float(c)
    for method in ['highs-ds','highs-ipm']:
        s=linprog(obj,A_ub=mat(le),b_ub=rhs,A_eq=mat(eq)*100,b_eq=np.zeros(len(rhs)),bounds=bounds,
             method=method,options={'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9})
        if s.success:break
    assert s.success,(t,m,s.message)
    w=-(s.lower.marginals+s.upper.marginals)
    def rat(x):return Q(str(round(float(x),11)))
    L={x:rat(w[nodes.index(x)*3]) for x in H}
    M={x:rat(w[k*3+2]) for k,x in enumerate(nodes) if abs(w[k*3+2])>1e-11}
    u,v,w=K.moments(C,L,M)
    for a,b,c in [(300,308,315),(308,315,300),(315,300,308)]:
        L[a]-=(2*w-(b+c)*v+b*c*u)/((a-b)*(a-c))
    return dict(L={str(t):str(w) for t,w in L.items()},M={str(t):str(w) for t,w in M.items()},m=m)
def need(C,b,l,r,J):
    return Q(132)-b-sum(map(abs,C))*J*(r-l)**2/8
def build(l,r,label,depth=0):
    E,J=cases[label]
    C,U=slot(l,r)
    cert=[]
    for t,b in zip([l,r],U):
        gap=need(C,b,l,r,J)
        for m in ([8,32,64] if depth<4 else [32,128]):
            rec=find(t,C,J,E,m)
            margin=bound(rec,t,C,gap,J,E)
            if margin>0:
                cert.append(rec)
                break
            if margin<Q('-.04'):break
        if margin<=0:
            assert depth<8,(float(l),float(r),label,float(margin))
            mid=(l+r)/2
            return build(l,mid,label,depth+1)+build(mid,r,label,depth+1)
    return [dict(l=str(l),r=str(r),label=label,cert=cert)]
def verify(records):
    for label,(E,J) in cases.items():
        left=Q('301.5')
        margins=[];mesh=[]
        for row in records:
            if row['label']!=label:continue
            l,r=Q(row['l']),Q(row['r'])
            assert l==left and l<r and len(row['cert'])==2
            C,U=slot(l,r)
            for t,b,rec in zip([l,r],U,row['cert']):
                margin=bound(rec,t,C,need(C,b,l,r,J),J,E)
                assert margin>0
                margins.append(margin)
                mesh.append(rec['m'])
            left=r
        assert left==Q('305.5')
        print(label,'excluded through J',float(J),'cells',len(mesh)//2,'smallest Hz margin',format(float(min(margins)),'.7g'),'meshes',Counter(mesh))
def generate():
    rows=[]
    cuts=sorted(set([Q(k,8) for k in range(301*8+4,305*8+5)]+[Q(k)-delay for k in range(310,314)]))
    for label in cases:
        for l,r in zip(cuts,cuts[1:]):rows.extend(build(l,r,label))
        print(label,len(rows),'cumulative',flush=True)
    Path('cert.json').write_text(json.dumps(rows,separators=(',',':'))+'\n')
if __name__=='__main__':
    if '--build' in sys.argv:generate()
    verify(json.loads(Path('cert.json').read_text()))
