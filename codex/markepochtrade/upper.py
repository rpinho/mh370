from pathlib import Path
import csv,sys,json
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix
sys.path.insert(0,'../../marktimesweep/src')
import sweep as S
from certify import Q,H,delay,radio,H0,end,projection,arb,R,satellite,norm,add,mul,sub
import kernel as K
J=Q('3.155')
cases={'exact':Q(0),'rounded':Q('0.1524')}
def mesh(m,w):
    # Linearly interpolate acceleration, and integrate velocity and height.
    count=19*m+1;d=1/m
    eq=[];ub=[];bounds=[];rhs=[]
    for j in range(count):
        h0=H[298+j//m]-H[303]+70*(j//m-5)
        e=w*Q('0.99999')
        bounds.extend([(float(h0-e),float(h0+e)) if j%m==0 else (None,None),(None,None),(-5.99999,5.99999)])
        if j==count-1:break
        for k,row in enumerate(([1,d,d*d/3,-1,0,d*d/6],[0,1,d/2,0,-1,d/2])):
            eq.extend((2*j+k,j*3+i,x) for i,x in enumerate(row) if x)
        for sign in [1,-1]:
            ub.extend([(len(rhs),3*j+2,sign),(len(rhs),3*j+5,-sign)])
            rhs.append(d*3.15499)
    def mat(data):
        i,j,x=zip(*data)
        return coo_matrix((x,(i,j)),shape=(len(rhs),count*3)).tocsr()
    eqM=mat(eq)*128;ubM=mat(ub)
    def solve(t):
        b,c=S.terms(t)
        C=np.array([c[0,0],-c[1,1]])
        obj=np.zeros(3*count)
        for a,u in zip(C,t+np.array([0.,8.027])):
            x=(u-298)*m;k=int(x);p=x-k
            obj[3*k+1]-=a
            obj[3*k+2]-=a*d*p*(1-p/2)
            obj[3*k+5]-=a*d*p*p/2
        r=linprog(obj,A_ub=ubM,b_ub=rhs,A_eq=eqM,b_eq=np.zeros(len(rhs)),bounds=bounds,method='highs-ds',
                  options={'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9})
        assert r.success,r.message
        F=b[0,0]-b[1,1]-70*C.sum()-r.fun
        return 138-F,r.x.reshape(-1,3)
    return solve
def grid():
    out=[]
    for label,w in cases.items():
        for m,p in [(8,32),(16,256),(32,1024)]:
            solve=mesh(m,w)
            if m==8:lo,hi=301.5,305.5
            elif m==16:lo,hi=t-.08,t+.08
            else:lo,hi=t-.014,t+.014
            cells=[]
            for i in range(round(lo*p),round(hi*p)+1):
                u=i/p
                delta,_=solve(u)
                cells.append((delta,u))
                out.append([label,m,u,round(delta,9)])
            lowest,t=min(cells)
            print(label,'m',m,'best t',t,'delta',round(lowest,8),'fixed',round(solve(303.5)[0],8),flush=True)
    with open('scan.csv','w') as g:
        w=csv.writer(g,lineterminator='\n');w.writerow(['label','mesh','t','approx_delta']);w.writerows(out)
if __name__=='__main__':grid()
