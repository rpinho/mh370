from fractions import Fraction as Q
from pathlib import Path
from zipfile import ZipFile
from io import TextIOWrapper
import csv,json
T=(Q('303.5'),Q('311.527'))
epochs=range(298,318)
def heights():
    with ZipFile('../../markradio15/src/boeing.zip') as z:
        rows=list(csv.reader(TextIOWrapper(z.open('Case 04.csv'))))[1:]
    H={i:Q(rows[i][-1])*Q('0.3048') for i in epochs}
    assert max(abs(H[k-1]+H[k+1]-2*H[k]) for k in range(299,317))+4*Q('0.1524')+32*Q(4,3)<60
    return H
def frequencies(cap,ep1,ep2):
    a=cap if cap else 60
    es=json.loads(Path('radio.json').read_text())
    def entry(i,ep):
        r,=[x for x in es if x['cap']==a and x['epoch']==i and x['ep']==ep]
        assert Q(r['vU'])<0
        return r
    e=entry(303,ep1);f=entry(311,ep2)
    return Q(132)-Q(e['bU'])+Q(f['bL']),[Q(e['cL']),-Q(f['cU'])]
def integral(b0,b1,b2,d,depth=8):
    if (min(b0,b1,b2)>=0 or max(b0,b1,b2)<=0 or not depth):
        return d*(abs(b0)+abs(b1)+abs(b2))/3
    l=(b0+b1)/2;r=(b1+b2)/2;m=(l+r)/2
    return integral(b0,l,m,d/2,depth-1)+integral(m,r,b2,d/2,depth-1)
def moments(C,L,M):
    return [sum(L.values()),sum(t*w for t,w in L.items())-sum(C),
       sum(t*t*w/2 for t,w in L.items())+sum(M.values())-sum(t*w for t,w in zip(T,C))]
def distribute(M,m):
    # Each eligible acceleration mass can average over its centered cell.
    atoms={};slopes={}
    for x,w in M.items():
        if m and x-Q(1,m) in M and x+Q(1,m) in M:
            for sign in (1,-1):
                z=x-sign*Q(1,2*m)
                slopes[z]=slopes.get(z,0)+sign*w*m
        else: atoms[x]=w
    return atoms,slopes
def cells(C,L,M,m):
    # Sweep over all poles. Use a polynomial in u over each open cell.
    M,S=distribute(M,m)
    poles=sorted(map(Q,set(L)|set(T)|set(M)|set(S)))
    a=b=c=Q(0)
    for x,y in zip(poles,poles[1:]):
        # initial polynomial vanishes. Crossing a pole removes its contribution.
        if x in L:
            a+=L[x]/2;b-=L[x]*x;c+=L[x]*x*x/2
        if x in T:
            j=T.index(x);b+=C[j];c-=C[j]*x
        if x in M:c+=M[x]
        if x in S:b+=S[x];c-=S[x]*x
        d=y-x
        left=(a*x+b)*x+c;right=(a*y+b)*y+c
        yield x,y,left,left+d*(2*a*x+b)/2,right
def kernel(C,L,M,m=0):
    return sum(integral(a,b,c,y-x) for x,y,a,b,c in cells(C,L,M,m))
def check(rec,H):
    D,C=frequencies(rec['cap'],rec['ep1'],rec['ep2'])
    L={int(k):Q(w) for k,w in rec['heights'].items()}
    M={Q(k):Q(w) for k,w in rec['accels'].items()}
    assert set(L)==set(H) and all(298<=t<=317 for t in M)
    assert rec['cap'] or not M
    assert moments(C,L,M)==[0,0,0]
    E=Q(rec['halfwidth'])*Q('0.3048')
    b=sum(H[t]*w+E*abs(w) for t,w in L.items())+rec['cap']*sum(map(abs,M.values()))
    pair=kernel(C,L,M),kernel(C,L,M,rec['mesh'])
    assert all(isinstance(k,Q) and k>0 for k in pair)
    K=min(pair)
    J=(D-b)/K
    assert J<32
    return J,b,K
if __name__=='__main__':
    H=heights()
    for rec in json.loads(Path('duals.json').read_text()):
        J,b,K=check(rec,H)
        assert Q(rec['lower'])<=J<Q(rec['lower'])+Q('0.00001')
    print('Exact objective, annihilation and integration checks passed')
