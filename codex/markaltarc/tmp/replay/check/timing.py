from assess import *
import os
sys.path.insert(0,str(ROOT.resolve()))
import masks
# For an upward move by H then a horizontal move by D at height H,
# delay decrease <= K (vertical*H + horizontal*D) for D <= 60 km, H<=14 km.
def rates(x,y,r,S):
    u=xyz(x,y)
    normal=xyz(x,y,1)-u
    a=(((S-u)*normal).sum(axis=-1)/norm(S-u))
    assert norm(S)-6400000>35e6
    amin=a.min()-(r+60000)/6.3e6-(r+60000*1.003+14000)/35e6-1e-6
    amax=a.max()+r/6.3e6+r/35e6+1e-6
    assert amin>.59 and amax<.65
    return amax,np.sqrt(1-amin**2)*1.003
def test():
    rng=np.random.default_rng(151005)
    n=4096
    x=rng.uniform(91.8,92.7,n);y=rng.uniform(-36.2,-35.7,n)
    d=rng.uniform(0,60000,n);h=rng.uniform(0,14000,n)
    for s in sat.reshape((-1,3)):
        az=G.inv(x,y,np.full(n,np.rad2deg(np.arctan2(s[1],s[0]))),np.full(n,.5))[0]
        az[n//2:]=az[n//2:]+rng.uniform(-180,180,n//2)
        u,v,_=G.fwd(x,y,az,d)
        a,b=rates(x,y,0,s)
        low=delay(x,y,0,s)-K*(a*h+b*d)
        assert (low<=delay(u,v,h,s)).all()
        assert (low+1000>delay(u,v,h,s)).all()
    print('Timing upper displacement checks, inward/random directions and +1000 us negatives',n*4)
def score(base,slope,vertical,dist,h,scale):
    # Four single inequalities plus two joint constraints, use lower delay bound only.
    low=base-K*(vertical*h+slope*dist)
    val=masks.margins(low)
    rate=val-masks.margins(low-1000*K*slope)
    assert np.min(rate)>0
    return 1000*((val-scale)/rate).max(axis=-1)
def run():
    x,y,r=blocks(spans('possible'),1)
    r=r.max()+.01
    refs=np.r_[0,np.loadtxt(ROOT/'clock.csv',delimiter=',',skiprows=1)[:,1]]
    tab=[]
    root=Path.cwd()
    for ep,S in zip(['hermite','linear'],sat):
        base=np.array([delay(x,y,0,s).min()-K*r-1e-6 for s in S])
        v,d=np.array([rates(x,y,r,s) for s in S]).T
        print(ep,'base us',base,'vertical',v,'horizontal',d)
        for z in [0,14000]:
            for scale in [1,2]:
                print('height cap',z,'width',scale,'first/second free independent travel floor [m] A,B',score(base,d,v,0,z,scale))
        os.chdir(ROOT)
        k,m,T,V,Q=masks.cells(ep)
        os.chdir(root)
        radius=masks.radius(Q)
        h=Q[...,2].max(axis=-1)+1
        assert np.all((h<14000)&(h>=0))
        alpha=1+2.6*radius/6.3e6
        primary=(T[:,0]<=refs[k]+60)&(T[:,2]>=refs[k]-60)
        print('inherited BFO coarse gate all, near',len(k),primary.sum())
        for scale in (1,2):
            unpadded=score(base,d,v,radius+3,h,scale)
            need=unpadded/alpha.max(axis=1)[:,None]-120.01
            assert np.max((radius+3)+(need.max(axis=-1)[:,None]+120)*alpha)<60000
            for gate,cond in [('near',primary),('all',np.ones_like(primary))]:
                for j in np.unique(k[cond]):
                    subset=cond&(k==j)
                    req=need[subset]
                    row=dict(ep=ep,gate=gate,scale=scale,case=j,BFO_candidates=subset.sum(),
                        A_m=np.floor(req[:,0].min()),B_m=np.floor(req[:,1].min()),both_m=np.floor(req.max(1).min()),
                        possible2km=(req.max(1)<=2000).sum(),possible10km=(req.max(1)<=10000).sum())
                    tab.append(row)
    with open('limits.csv','w') as f:
        w=csv.DictWriter(f,list(tab[0]),lineterminator="\n");w.writeheader();w.writerows(tab)
if __name__=='__main__':
    if sys.argv[1]=='test':test()
    else:run()
