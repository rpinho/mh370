from itertools import combinations
import numpy as np
from shared import geo,write

def margin(x):
    return x[...,0,0]+x[...,1,1]-x[...,0,1]-x[...,1,0]
def stress():
    rng=np.random.default_rng(124095);n=8192
    z=np.zeros((n,2,2));z[:,[0,1],[0,1]]=rng.uniform(.001,10,(n,2))
    y=z+rng.normal(2,100,(n,1,2))+rng.normal(2,100,(n,2,1))
    assert np.all(margin(y)>0) and np.max(abs(margin(y)-margin(z)))<1e-10
    assert np.all(margin(y[...,::-1])<0)
    ix=rng.integers(0,2,n,dtype=bool)
    y[ix]=y[ix,:,::-1]
    print('paired control count',n,'label scramble',int((margin(y)>0).sum()))
    assert abs(np.mean(margin(y)>0)-.5)<.02
def assess(a,t,arc,matrices):
    stats=[];records=[]
    for lag,entries in matrices.items():
        for size,lo,hi,maxdist in [(125,95,155,175),(500,400,600,625)]:
            edges=[]
            for V,L in entries:
                for i,j in combinations(range(len(V)),2):
                    b,c=V[i],V[j]
                    s=abs(arc[b]-arc[c])
                    if not (lo<=s<=hi):continue
                    d=geo.inv(*a[b],*a[c])[2]*.001
                    if d>maxdist:continue
                    q=L[np.ix_([i,j],[i,j])]
                    z=margin(q)
                    win=.5 if abs(z)<1e-12 else int(z>0)
                    gap=abs(t[c]-t[b])/86400
                    edges.append([gap,abs(s-size),int(b),int(c),s,d,win,z])
            edges.sort()
            used=set();out=[]
            for g,_,i,j,s,d,win,z in edges:
                include=int(i not in used and j not in used)
                if include:used.update([i,j])
                records.append([lag*30,size,i,j,s,d,g,include,win,z])
                out.append([g,include,win,z])
            for name,select in [('all',out),('greedy',[r for r in out if r[1]]),
                                ('near_time',[r for r in out if r[0]<=30]),
                                ('near_time_unique',[r for r in out if r[1] and r[0]<=30])]:
                if select:
                    gap,_,w,m=np.array(select).T
                    row=[len(w),int(sum(w==1)),int(sum(w==0)),int(sum(w==.5)),w.mean(),np.median(gap),np.mean(m)]
                else:row=[0,0,0,0,None,None,None]
                stats.append([lag*30,size,name,*row])
    write('matches','day km i j along geodesic days_apart unique win margin',records)
    write('actual','day km subset pairs win loss tied rate median_days mean_margin',stats)
