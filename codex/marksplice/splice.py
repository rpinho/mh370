import csv,zipfile
import numpy as np
from scipy.interpolate import make_interp_spline,BPoly
from scipy.sparse import eye,kron,hstack,coo_matrix
from scipy.optimize import linprog
from pathlib import Path
from math import factorial
def save(file,rows):
    with open(file,'w') as fp:
        w=csv.DictWriter(fp,list(rows[0]),lineterminator='\n')
        w.writeheader()
        for v in rows:w.writerow({k:float(x) if isinstance(x,np.floating) else x for k,x in v.items()})
def inputs():
    root,zip_path=[x.split()[-1] for x in Path('INPUTS').read_text().splitlines()]
    with zipfile.ZipFile(zip_path) as z:
        q=np.loadtxt(z.open('Case 04.csv'),skiprows=1,delimiter=',',usecols=(0,3))
    assert np.all(q[:,0]==np.arange(454))
    heights=q[:,1]*.3048
    ref=make_interp_spline(q[:,0],heights,k=5)
    outer=np.stack([q[:,0],heights]+[np.round(ref(q[:,0],nu=i),10) for i in (1,2,3)],axis=1)
    broad=np.loadtxt(root,delimiter=',',skiprows=1)
    assert np.all(np.diff(broad[:,0])>0)
    assert np.max(abs(heights[298:318]-broad[broad[:,0]%1==0,1]))<1e-8
    return heights,outer,broad,ref
def quadrature(x,d,j1):
    # Integrate jerk against polynomial kernels on each interval.
    u=np.array([.5-np.sqrt(1/12),.5+np.sqrt(1/12)])
    J=(1-u)*x[...,3,None]+u*j1[...,None]
    b=d[...,None]*(1-u)
    out=[]
    for i in range(3):
        out.append(sum(d**(k-i)*x[...,k]/factorial(k-i) for k in range(i,3))+d*np.mean(J*b**(2-i),axis=-1)/factorial(2-i))
    return np.stack(out,axis=-1)
def coeff(d):
    # Constant slope of jerk is the fourth derivative of height.
    F=np.array([[d**(k-i)/factorial(k-i) if k>=i else 0 for k in range(4)] for i in range(3)])
    G=np.array([d**(3-i)/factorial(4-i) for i in range(3)])
    F[:,3]-=G
    R=-np.eye(4)[:3];R[:,3]+=G
    return F,R
def consistency(seq):
    x=seq[:,1:]
    return np.max(abs(quadrature(x[:-1],np.diff(seq[:,0]),x[1:,3])-x[1:,:3]),axis=0)
def fit(h0,h1,heights,m,A):
    t0=int(h0[0]);t1=int(h1[0])
    n=(t1-t0)*m
    t=np.linspace(t0,t1,n+1)
    f,r=coeff(1/m)
    eq=kron(eye(n,n+1),f)+kron(eye(n,n+1,1),r)
    eq=hstack((eq,np.zeros((3*n,1))),format='csr')
    mean_v=(heights[t1]-heights[t0])/(t1-t0)
    trend=(t-t0)*mean_v+heights[t0]
    b=[(None,None),(None,None),(-A,A),(None,None)]*(n+1)+[(0,None)]
    for k in range(0,n+1,m):
        b[4*k]=(heights[t0+k//m]-trend[k],)*2
    for j in range(3):
        b[1+j]=(h0[j+2],)*2
        b[4*n+1+j]=(h1[j+2],)*2
    b[1]=(h0[2]-mean_v,)*2
    b[4*n+1]=(h1[2]-mean_v,)*2
    rows=[];cols=[];vals=[];rhs=[]
    def add(pairs,limit):
        for k,v in pairs:
            rows.append(len(rhs));cols.append(k);vals.append(v)
        rhs.append(limit)
    for k in range(0,n+1):
        for sign in (-1,1):
            add([(4*k+3,sign),(len(b)-1,-1)],0.)
            if k<n:add([(4*k+2,sign),(4*k+3,sign/(2*m))],A)
    le=coo_matrix((vals,(rows,cols)),shape=(len(rhs),len(b)))
    c=np.zeros(len(b));c[-1]=1.
    res=linprog(c,A_ub=le,b_ub=rhs,A_eq=100*eq,b_eq=np.zeros(3*n),bounds=b,
        method='highs',options={'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9})
    if res.status==2:return None
    assert res.success,res.message
    path=np.column_stack((t,res.x[:-1].reshape(-1,4)))
    if consistency(path).max()>=1e-7:
        # A rank-tolerant presolve can in rare cases spoil integration accuracy.
        res=linprog(c,A_ub=le,b_ub=rhs,A_eq=100*eq,b_eq=np.zeros(3*n),bounds=b,
            method='highs-ds',options={'presolve':False,'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9})
        assert res.success
        path=np.column_stack((t,res.x[:-1].reshape(-1,4)))
    assert consistency(path).max()<1e-7,(m,A,consistency(path))
    path[:,1]+=trend
    path[:,2]+=mean_v
    assert consistency(path).max()<1e-7
    return path
if __name__=='__main__':
    h,ref,broad,_=inputs()
    print('broad residual',consistency(broad))
    scores=[]
    for j in [298,317,302,313]:
        left=j<310
        a=ref[288] if left else broad[broad[:,0]==j][0]
        b=broad[broad[:,0]==j][0] if left else ref[327]
        for A in [5.99999,7.99999,15.99999]:
            for m in [4,8,16,32]:
                x=fit(a,b,h,m,A)
                scores.append(dict(seam=j,m=m,cap=round(A,2),feasible=x is not None,J='' if x is None else abs(x[:,4]).max(),peak_a='' if x is None else abs(x[:,3]).max()))
                if m==32:print(scores[-1],flush=True)
    save('scores.csv',scores)
