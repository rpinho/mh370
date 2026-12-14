from pathlib import Path
import sys, csv, json
import numpy as np
from scipy.interpolate import PchipInterpolator,make_interp_spline
from scipy.sparse import coo_matrix
from scipy.optimize import linprog
from zipfile import ZipFile
sys.path.insert(0,'../../markradio15/src')
import fields as F
site=(92.4070625,-35.8235625)
with ZipFile('../../markradio15/src/boeing.zip') as z:
    raw=np.loadtxt(z.open('Case 04.csv'),skiprows=1,delimiter=',')
data=raw[:,1:]*[1852,1852,.3048]
end=np.loadtxt('../../markaltcontinue/src/trajectory.csv',delimiter=',',skiprows=1)[-1,1:3]
f=PchipInterpolator(raw[:,0],data)
spline=make_interp_spline(raw[:,0],data[:,2],k=5)
ep=['hermite','linear']
def xy(t):
    ts=t+np.array([0,8.027])
    return F.rotate(f(ts)-np.r_[data[-1,:2]+end,0],145),F.rotate(f(ts,1),145)
def direct(t,h,v):
    q,w=xy(t)
    q[:,2]=h; w[:,2]=v
    r=np.array([F.exact(*site,q[None],w[None],e)[:,0,:] for e in ep])
    return r[:,1],np.max(abs(F.margins(r[:,0,:])))
def terms(t):
    q,w=xy(t)
    w[:,2]=0
    y=np.array([F.exact(*site,q[None],w[None],e)[1,0] for e in ep])
    w[:,2]=1
    z=np.array([F.exact(*site,q[None],w[None],e)[1,0] for e in ep])
    return y,z-y
def cost(t,width,m=8,need=132.001):
    T=t+np.array([0,8.027])
    pre,coef=terms(t)
    nodes=np.unique(np.r_[np.arange(298,317,1/m),317,T])
    k=4*len(nodes)
    eq=[];ub=[];rhs=[];bounds=[(None,None)]*k+[(0,None)]
    def add(a,r):
        ub.extend((len(rhs),j,x) for j,x in a)
        rhs.append(r)
    for i,u in enumerate(nodes):
        j=4*i
        if u==int(u):
            p=data[int(u),2]-data[303,2]+70*(u-303)
            e=width*.3048
            bounds[j]=(p-e,p+e)
        bounds[j+2]=(-5.9999,5.9999)
        for s in [-1,1]:add([(j+3,s),(k,-1)],0)
        if j+4==k:break
        d=nodes[i+1]-u
        for s in [-1,1]:add([(j+2,s),(j+3,s*d/2)],5.9999)
        for h,a in enumerate([[1,d,d*d/2,d**3/8,d**3/24],[0,1,d,d*d/3,d*d/6],[0,0,1,d/2,d/2]]):
            eq.extend((3*i+h,j+col,x) for col,x in zip([0,1,2,3,7],a) if x)
            eq.append((3*i+h,j+4+h,-1))
    r,s=np.searchsorted(nodes,T)
    for a in range(2):
        for b in range(2):
            u,v=coef[a,0],coef[b,1]
            add([(4*r+1,-u),(4*s+1,v)],pre[a,0]-pre[b,1]-70*(u-v)-need)
    def sparse(rows,count):
        i,j,x=zip(*rows)
        return coo_matrix((x,(i,j)),shape=(count,k+1)).tocsr()
    M=sparse(eq,3*(len(nodes)-1))
    objective=np.zeros(k+1);objective[-1]=1
    sol=linprog(objective,A_eq=M*4096,b_eq=np.zeros(M.shape[0]),A_ub=sparse(ub,len(rhs)),b_ub=rhs,bounds=bounds,
        method='highs-ipm',options={'primal_feasibility_tolerance':1.e-9,'dual_feasibility_tolerance':1.e-9})
    if not sol.success:
        assert sol.status==2,(t,width,sol.message)
        return None,None
    Y=sol.x[:-1].reshape(-1,4)
    Y[:,0]+=data[303,2]-70*(nodes-303)
    Y[:,1]-=70
    bfo,margin=direct(t,Y[[r,s],0],Y[[r,s],1])
    lo=max(17.,np.max([164,-20]-bfo-[6,0]))
    hi=min(130.,np.min([210,26]-bfo-[6,0]))
    assert margin<1 and lo<hi
    return dict(J=sol.fun,clock=margin,warm=(lo+hi)/2,contrast=bfo[:,0].min()-bfo[:,1].max()),np.column_stack([nodes,Y])
def scan():
    rows=[]
    for t in np.arange(301.5,305.5001,1/32):
        T=t+np.array([0,8.027])
        fr,margin=direct(t,spline(T),spline(T,1))
        d=dict(t=t,baseline=fr[:,0].min()-fr[:,1].max(),clock=margin)
        for label,w in [('exact',0),('rounded',.4999)]:
            r,_=cost(t,w)
            d[label]=r['J'] if r else None
        rows.append(d)
    with open('scan.csv','w') as g:
        w=csv.DictWriter(g,list(rows[0]),lineterminator='\n')
        w.writeheader();w.writerows(rows)
    for span in [.5,2]:
        a=[r for r in rows if abs(r['t']-303.5)<=span]
        print('span',span,'baseline best',max(a,key=lambda r:r['baseline']))
        for label in ['exact','rounded']:
            print(label,sorted([r for r in a if r[label]],key=lambda r:r[label])[:2])
def controls():
    rng=np.random.default_rng(715831)
    n=4096
    t=rng.uniform(301.5,305.5,n)
    T=t[:,None]+[0,8.027]
    q=F.rotate(f(T)-np.r_[data[-1,:2]+end,0],145)
    v=F.rotate(f(T,1),145)
    assert np.max(abs(T[:,1]-T[:,0]-8.027))<1e-12
    for e in ep:
        pred=F.exact(*site,q,v,e)[1]
        inj=[182,-2]-rng.uniform(-28,18,(n,2))-rng.uniform(17,130,(n,1))-rng.uniform(0,6,(n,1))*[1,0]
        for k in range(2):
            x,y,h=q[:,k].T
            lon,lat,_=F.g.fwd(np.full(n,site[0]),np.full(n,site[1]),np.degrees(np.arctan2(x,y)),np.hypot(x,y))
            _,a,c=F.terms(lon,lat,h,k,e)
            v[:,k,2]=(inj[:,k]-a-(v[:,k,:2]*c[:,:2]).sum(1))/c[:,2]
        y=F.exact(*site,q,v,e)[1]
        assert np.max(abs(y-inj))<1.e-9
        assert np.all(F.freq(y,y)<0) and np.all(F.freq(y[:,::-1],y[:,::-1])>0)
        scrambled=np.column_stack([y[:,0],rng.permutation(y[:,1])])
        assert np.min(abs(y[:,0]-np.roll(y[:,0],1)))>1.e-8
        print(n,e,'radio injections recovered, reversed rejected; shuffled accepted',np.sum(F.freq(scrambled,scrambled)<0))
if __name__=='__main__':
    controls();scan()
