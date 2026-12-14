"""Post-freeze stress tests. No tuning to endpoint data."""
from audit import *
# R600 duplicate request at KLIA. ATSB December update, p3.
T600=np.array([-4.587,-3.587])
Sc=sat0[0]+T600[:,None]*(sat0[1]-sat0[0])/300
B600=19380-4600-delay(KL,Sc)
def arc_negative():
    # Solve for longitudes which give identical BTO at distinct latitudes.
    # cos(lon-az_s) = (|s|^2+|a|^2-r^2-2*z_s*z_a)/(2*hypot(sx,sy)*hypot(ax,ay)).
    lat=np.random.default_rng(703).uniform(-39,-15,10000)
    x,_,z=xyz(lat,np.zeros_like(lat),10).T
    u,v,w=S[0]
    r=(obs-B)*C/2-norm(S[0]-GES)
    arg=(norm(S[0])**2+x*x+z*z-r*r-2*z*w)/(2*np.hypot(u,v)*x)
    assert np.all(abs(arg)<1)
    lon=np.degrees(np.arctan2(v,u)+np.arccos(arg))
    p=xyz(lat,lon,10)
    err=delay(p,S[0])+B-obs
    secondary=delay(p,S[1])+B-ack
    assert max(abs(err))<1e-7
    print('same-arc control max primary error, secondary spread us',np.max(abs(err)),np.ptp(secondary))
    print('holdout R600 predicted minus actual us',B-B600)
    assert np.all(abs(B600-B)<62)
    for ix in [slice(0,7),slice(7,11),slice(11,17)]:
        print('ground block omitted, bias change us',np.delete(bias,ix).mean()-B)
def stress(i):
    d=np.load(f'../../markgrid/src/seeds/s0_{i}.npz')
    a,b=d['arc7_lat'],d['arc7_lon']
    r=delay(xyz(a,b,10),S[0])+B-obs
    k=len(a)//10
    top=lambda x:set(np.argsort(abs(x),kind='stable')[:k])
    print('archive',i,'request Gaussian relative likelihood min median max',np.quantile(np.exp(-.5*(r/62)**2),[0,.5,1]))
    for tag,diff in [('same-channel',B600.mean()-B),('minus_iid_SE',-bias.std(ddof=1)/np.sqrt(17)),('plus_iid_SE',bias.std(ddof=1)/np.sqrt(17))]:
        new=r+diff
        print(tag,'shift us, median error, 2sd count, retention, rank correlation',diff,np.median(new),
              np.sum(abs(new)<=124),len(top(r)&top(new))/k,spearmanr(abs(r),abs(new)).statistic)
if __name__=='__main__':
    arc_negative()
    for i in [0,1]: stress(i)
    for i in [0,1]:
        d=np.load(f'../../markgrid/src/seeds/s0_{i}.npz')
        a,b=d['arc7_lat'],d['arc7_lon']
        r=delay(xyz(a,b,10),S[0])+B-obs
        print('guaranteed 2sigma if epoch uncertain by 8.027s, same satellite epoch',sum(abs(r)+motion<=124))
        # Regression tests of the frozen settings on hash-locked data.
        assert len(a)==[2822,2907][i] and np.max(abs(r))<124
        assert np.isclose(np.median(r),[29.74591774,31.77348104][i],atol=1e-5)
        assert np.isclose(B,-495679.0703020123,rtol=0,atol=1e-5)
        assert np.isclose(B600.mean()-B,-18.97500227,rtol=0,atol=1e-5)
