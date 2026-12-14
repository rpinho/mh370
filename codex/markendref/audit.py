from config import *
import numpy as np
import json
from scipy.spatial import cKDTree
R=6371.0088

def xyz(x):
    a,b=np.radians(x).T
    return np.c_[np.cos(a)*np.cos(b),np.cos(a)*np.sin(b),np.sin(a)]
def hav(a,b):
    x,y=np.moveaxis(np.radians(a),-1,0)
    z,w=np.moveaxis(np.radians(b),-1,0)
    return 2*R*np.arcsin(np.sqrt(np.sin((x-z)/2)**2+np.cos(x)*np.cos(z)*np.sin((y-w)/2)**2))
def cap(x,r):
    v=xyz(x)
    return cKDTree(v).query_ball_point(v,2*np.sin(r/(2*R)),return_length=True)
def controls():
    rng=np.random.default_rng(490)
    for _ in range(2000):
        a=rng.uniform([-36,90],[-30,100],(40,2))
        b=a.copy()
        b[:12]=a[0]+rng.normal(0,.0005,(12,2))
        c=b.copy()
        c[:,1]=np.roll(c[:,1],12)
        for j,x in enumerate([a,b,c]):
            counts=cap(x,1)
            assert np.array_equal(counts,(hav(x[:,None],x[None])<=1).sum(1))
            assert (counts.max()>=12)==(j==1)
def analyze(x,a,s,g=None):
    n=len(x)
    out={'n':n}
    for t,u in [('end',x),('arc7',a)]:
        out[t+'_distinct_exact_2_3_4']=[len(np.unique(v,axis=0)) for v in [u,*[u.round(k) for k in (2,3,4)]]]
    if g:
        f,p,pa,y,ok=[g[k][s] for k in ('f','p','pa','shift','passcut')]
        _,idx,cnt=np.unique(f,return_counts=True,return_inverse=True)
        out.update(roots=len(cnt),last_elite_slots=len(set(pa)),largest=int(cnt.max()),family_kish=float(n**2/(cnt@cnt)),path_params_distinct=len(np.unique(p,axis=0)),cruise_distinct=len(np.unique(p[:,:5],axis=0)),angle_boundary=int((abs(p[:,-1])==90).sum()),rotated_in_band=int(ok.sum()),rotated_km_p0_50_100= np.percentile(hav(x[ok],y[ok]),[0,50,100]).tolist())
        w=1/cnt[idx]/len(cnt)
        keep=idx!=cnt.argmax()
    for r in [1,5,10,25,50]:
        counts=cap(x,r)
        hit=counts.argmax()
        d=hav(x,x[hit])
        assert np.count_nonzero(d<=r)==counts[hit]
        stats={'max':int(counts[hit]),'center':x[hit].tolist(),'arbitrary_bound':int(cap(x,2*r).max())}
        if g:
            v=xyz(x)
            groups=cKDTree(v).query_ball_point(v,2*np.sin(r/(2*R)))
            byfamily=np.array([w[h].sum() for h in groups])
            if r==25:
                ties=counts==counts.max()
                alt_ties=np.isclose(byfamily,byfamily.max(),atol=1e-13,rtol=0)
                shifts=hav(x[ties][:,None],x[alt_ties][None])
                stats['tie_shift_range_km']=[float(shifts.min()),float(shifts.max())]
                stats['tied_peak_root_counts']=[len(set(f[groups[j]])) for j in np.where(ties)[0]]
            stats.update(top_root_count=len(set(f[d<=r])),equal_root_max=float(byfamily.max()),equal_root_shift_km=float(hav(x[hit],x[byfamily.argmax()])),drop_largest_n=int(keep.sum()),drop_largest_max=int(cap(x[keep],r).max()))
        out[str(r)]=stats
    return out
if __name__=='__main__':
    controls()
    d=np.load(root/'results/viable_endpoints.npz')
    out={}
    for c in classes:
        ix=d['model_class']==c
        x=np.c_[d['end_lat'][ix],d['end_lon'][ix]]
        a=np.c_[d['arc7_lat'][ix],d['arc7_lon'][ix]]
        g=np.load(c+'.npz') if Path(c+'.npz').exists() else None
        for key,s in [('all',np.ones(len(x),bool)),('outside',~d['is_searched'][ix]&(d['dist_to_searched_km'][ix]>=15))]:
            out[c+'_'+key]=analyze(x[s],a[s],s,g)
    print(json.dumps(out,indent=2))
