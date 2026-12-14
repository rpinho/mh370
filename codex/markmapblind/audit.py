"""Check array domains and independently integrate 18,432 sampled centers."""
import numpy as np
from panels import names
from classify import classify
from registration import xy,project,zone,geofit

def sample(mask,t,sig):
    # Explicit Gaussian sum around each of the four surrounding pixel centers.
    # Unlike run.py this does not use image filtering or resampling.
    r=int(5*sig+.5)
    offsets=np.arange(-r,r+1)
    normal=np.exp(-.5*(offsets/sig)**2)
    normal/=normal.sum()
    i=np.floor(t).astype(int)
    dx,dy=(t-i).T
    img=np.pad(mask,r+2)
    total=np.zeros(len(t))
    for x,y,w in [(0,0,(1-dx)*(1-dy)),(1,0,dx*(1-dy)),(0,1,(1-dx)*dy),(1,1,dx*dy)]:
        row=i[:,1,None,None]+r+2+y+offsets[:,None]
        col=i[:,0,None,None]+r+2+x+offsets[None,:]
        total+=w*np.einsum('kij,i,j->k',img[row,col],normal,normal)
    return total

def main():
    a=np.load('coverage.npz',allow_pickle=False)
    assert a['epoch'].shape==(6,430,110)
    assert a['panel'].shape==(9,430,110)
    assert (a['epoch'][:5]==a['panel'][:5]).all()
    assert ((a['epoch'][-1]==3)==(a['panel'][5:]==3).any(0)).all()
    assert not (a['overlap']&(a['epoch'][-1]!=3)).any()
    both=(a['epoch']==3)
    for p in ['wide_','hue_','affine_']:
        both&=a[p+'epoch']==3
    print('Four-way marked intersection',both.sum((1,2)).tolist())
    ll=np.c_[a['lon_grid'].ravel(),a['lat_grid'].ravel()]
    rng=np.random.default_rng(318)
    for k,n in enumerate(names):
        f,g,h,b,_=classify(k)
        m,s,_=geofit(k)
        t=xy(m,project(ll,zone(k)))
        x,y=t.T
        ok=(x>=0)&(x<g.shape[1])&(y>=0)&(y<g.shape[0])
        sg=a['green'][k].ravel()
        boundary=ok&(sg>0.001)&(sg<.999)
        sel=np.r_[rng.choice(np.flatnonzero(ok),1024),rng.choice(np.flatnonzero(boundary if boundary.any() else ok),1024)]
        err=max(abs(sample(g,t[sel],s)-sg[sel]))
        assert err<1.e-6
        print(n,'maximum discrepancy',format(err,'.3g'))
if __name__=='__main__':main()
