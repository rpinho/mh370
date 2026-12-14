from fit import *
from pyproj import Transformer
def entries():
    cart=Transformer.from_crs(4979,4978,always_xy=True)
    def xyz(u,v):
        return np.stack(cart.transform(u,v,np.zeros_like(v)),axis=-1)*.001
    s=np.linspace(0,along[-1],int(np.ceil(along[-1]*20))+1)
    X,Y,_=line(s)
    Z=xyz(X,Y)
    assert np.max(abs(chord(X,Y)-Z))<1e-8
    # Euclidean nearest line sample defines a candidate whenever geodesic distance <= 62.5 km.
    distances,index=cKDTree(Z).query(xyz(x,y),distance_upper_bound=62.527)
    candidates=np.where(np.isfinite(distances))[0]
    S=s[index[candidates]]
    ok=np.asarray(geo.inv(x[candidates],y[candidates],*line(S)[:2])[2]/1000.<=62.5)
    near=candidates[~ok]
    for j in near:
        loc=S[np.searchsorted(candidates,j)]
        def loss(a):
            return geo.inv(float(x[j]),float(y[j]),*line(a)[:2])[2]/1000.
        D=distances[j]
        for i in range(28):
            lo,hi=along[i:i+2]
            if min(loss(lo),loss(hi))>62.5+hi-lo:continue
            D=min(loss(lo),loss(hi),minimize_scalar(loss,bounds=(lo,hi),method='bounded').fun)
            if D<=62.5:
                ok[np.searchsorted(candidates,j)]=True
                break
    fixes=candidates[ok]
    _,j=np.unique(ids[fixes],return_index=True)
    assert np.array_equal(fixes[j],a)
    print('Independent full-track finer grid confirms entries',len(j),'near-threshold refinements',len(near))
    # Compare observed coordinates for accidental same-day duplicates in any training lane.
    order=np.lexsort((ids,x,y,t))
    ix,iy=order[:-1],order[1:]
    dup=(t[ix]==t[iy])&(x[ix]==x[iy])&(y[ix]==y[iy])&(ids[ix]!=ids[iy])
    contaminated=np.unique(np.r_[ids[ix[dup]],ids[iy[dup]]])
    shared=np.isin(ids[a],contaminated)
    print('Archive shared daily fixes',dup.sum(),'unique IDs',len(contaminated),'shared cohort rows',np.flatnonzero(shared))
    mask=(out[:,-1]>=0)&u[a]
    print('Shared among retained undrogued',sum(shared&mask))
    if shared.any():
        tr=np.genfromtxt('traces.csv',delimiter=',',names=True,dtype=None,encoding='utf8')
        v=tr[(tr['variant']=='base')&(tr['km']==125)&(tr['und']==1)]
        for day in [30,90,180,360,510]:
            s=v[(v['day']==day)&~shared[v['cohort_index']]]
            print('Excluding all possible common track IDs',day,len(s),(s['winNE']+s['winSW']).mean()/2)
def scoring():
    # Independent recomputation from individual win/tie/loss codes.
    allrows=list(csv.DictReader(open('traces.csv')))
    tests=[r for r in allrows if r['variant']=='base' and r['km']=='125' and r['day']=='510' and r['und']=='1']
    assert len(tests)==52
    k=[2*float(r['win'+z]) for r in tests for z in ['NE','SW']]
    print('Base 125 km wins ties losses',k.count(2),k.count(1),k.count(0))
    assert k.count(1)==34 and sum(k)==96
    q=np.genfromtxt('performance.csv',names=True,delimiter=',',dtype=None,encoding='utf8')
    p=q[(q['day']==510)&(q['km']==125)&(q['variant']=='base')&(q['und']==1)&(q['subset']=='all')]
    assert len(p)==1 and abs(p['choice'][0]-sum(k)/208)<1e-8
    # Check baseline Model A geographic identity using literal coords_to_cell.
    g=grid(0,0)
    s=np.arange(2009.)
    c0=g.coords_to_cell(*line(s)[:2][::-1])
    c1=g.coords_to_cell(*line(s+125)[:2][::-1])
    assert sum(c0==c1)==764
    groups=[]
    for v in [125,500]:
        for key,grp in [(0,0),(1,0),(0,1),(1,1)]:
            g=grid(key,grp);u=np.arange(0.,along[-1]-v,1.)
            loc=np.stack([line(u)[:2],line(u+v)[:2]])
            direct=(np.floor((loc[:,0]-16-grp)/2)*1 + g.nlon*np.floor((loc[:,1]+48-key)/2))
            groups.append((v,key,grp,np.count_nonzero(direct[0]==direct[1])))
    print('Alternate floor audit',groups)
    print('Example alias pairs along line in 32–38 S')
    for left,right in [(32,34),(34,36),(36,38)]:
        lon,lat,_=line(s)
        ij=np.flatnonzero((c0==c1)&(lat<=-left)&(lat>=-right))
        if not len(ij):continue
        i=ij[len(ij)//2]
        print(s[i],np.round(line(s[i])[:2],5),np.round(line(s[i]+125)[:2],5),c0[i])
if __name__=='__main__':entries();scoring()
