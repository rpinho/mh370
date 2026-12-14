from pathlib import Path
import numpy as np
from pyproj import Geod
import json,csv

g=Geod(ellps='WGS84')
seed=130318
N=8192
cap=10.0
def offset(ctr,xy):
    x,y=xy.T
    lon,lat=g.fwd(np.full(len(x),ctr[0]),np.full(len(y),ctr[1]),np.rad2deg(np.arctan2(x,y)),1000*np.hypot(x,y))[:2]
    return np.c_[lon,lat]
def dist(centers,locs):
    a,b=centers.shape[0],locs.shape[0]
    x,y=centers.T
    X,Y=locs.T
    return g.inv(np.repeat(x,b),np.repeat(y,b),np.tile(X,a),np.tile(Y,a))[2].reshape(a,b)*.001
def shifts(rng):
    r=np.sqrt(rng.uniform(4,100,N))
    theta=rng.uniform(0,2*np.pi,N)
    local=np.c_[r*np.sin(theta),r*np.cos(theta)]
    along=rng.choice([-1,1],N)*rng.uniform(2.,10.,N)
    across=rng.uniform(-1.,1.,N)
    corridor=np.c_[along+across,along-across]/np.sqrt(2)
    return local,corridor
def metric(d,ts,hours=12):
    # Time-ordered columns, time in integer hours.
    assert d.shape[1]==len(ts) and (np.diff(ts)>0).all()
    adj=np.flatnonzero(np.diff(ts)==1)
    a=np.maximum(d[:,adj],d[:,adj+1]).min(axis=1,initial=cap)
    i=np.searchsorted(ts,ts-hours,side='right')-1
    valid=i>=0
    if valid.any():
        lower=np.minimum.accumulate(d,axis=1)[:,i[valid]]
        b=np.maximum(d[:,valid],lower).min(axis=1,initial=cap)
    else:b=np.full(len(d),cap)
    return np.c_[a,b]
def measured(center,disp,locs,ts):
    # Triangle inequality guarantees any in-range fix survives.
    nearby=dist(center[None,:],locs)[0]<=cap+np.linalg.norm(disp,axis=1).max()+1e-6
    q=offset(center,disp)
    return np.vstack([metric(dist(block,locs[nearby]),ts[nearby]) for block in np.array_split(q,max(1,len(q)//512))])
def ranks(m):
    # Include the target itself (row zero). Each column is one tested contrast.
    marginal=np.column_stack([np.searchsorted(np.sort(x),x,'right') for x in m.T])/len(m)
    minadj=np.searchsorted(np.sort(m.min(1)),m,'right')/len(m)
    return marginal,np.minimum(1,marginal*m.shape[1]),minadj

def pairs(ts,hours):
    i,j=np.triu_indices(len(ts),1)
    ok=(ts[j]-ts[i]==1) if hours==1 else (ts[j]-ts[i]>=hours)
    return i[ok],j[ok]
def brute(d,ts,hours):
    i,j=pairs(ts,hours)
    return np.maximum(d[:,i],d[:,j]).min(1,initial=cap)
def csvout(path,labels,rows):
    with open(path,'w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(labels.split())
        for row in rows:w.writerow([round(float(a),7) if isinstance(a,(float,np.floating)) else a for a in row])
