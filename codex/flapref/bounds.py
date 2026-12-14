from classify import near,geo,plain,write,G,origins
import numpy as np
from scipy.spatial.distance import cdist
from scipy.special import ndtr
from scipy.optimize import linear_sum_assignment
def cap(a,b,s):
    cost=ndtr(cdist(a,b)/(2*s))
    p,q=linear_sum_assignment(cost)
    best=cost[p,q].mean()
    assert best<=np.diag(cost).mean()+1e-14
    return best
def overlap():
    dist=G.inv(*origins[0],*origins[2])[2]/1000
    q=dist/20
    overlap=2*(np.arccos(q)-q*np.sqrt(1-q*q))/np.pi
    print('A/12062',dist,overlap,'planar Bayes',1-overlap/2)
    rng=np.random.default_rng(990011)
    n=1000000
    lon,lat=G.fwd(np.full(n,origins[0][0]),np.full(n,origins[0][1]),rng.uniform(-180,180,n),10000*np.sqrt(rng.uniform(size=n)))[:2]
    d=G.inv(lon,lat,np.full(n,origins[2][0]),np.full(n,origins[2][1]))[2]
    print('direct WGS overlap',np.mean(d<=10000))
    assert abs(np.mean(d<=10000)-overlap)<.002
def calibration(a,b):
    reference=a[:,:256];calibrate=a[:,256:]
    # For each label, nearest WGS84 train point. Calibrate finite-sample upper order statistic.
    q=int(np.ceil(.95*257))-1
    limits=np.array([np.sort(near(v,c)[1])[q] for v,c in zip(reference,calibrate)])
    d=np.stack([near(v,b.reshape(-1,2))[1] for v in reference])
    accepted=d<=limits[:,None]
    labels=np.repeat([0,1],b.shape[1])
    hit=accepted[labels,np.arange(len(labels))]
    count=accepted.sum(0)
    total=count==1
    return [*limits,float(np.mean(hit)),np.mean(count==0),np.mean(count==2),np.mean(total),np.mean(hit[total]) if total.any() else -1]
def controls():
    # equal variance kernels shifted along x. Integral of maximum of two densities.
    rng=np.random.default_rng(7174)
    a=np.repeat([[0.,0.]],64,axis=0)
    b=a+np.array([10.,0.])
    assert cap(a,a,1)==.5 and abs(cap(a,b,10)-ndtr(.5))<1e-12
    assert abs((rng.normal(size=8192)<.5).mean()-cap(a,b,10))<.02
    idx=rng.permutation(64)
    z=rng.normal(size=(64,2));assert cap(z,z[idx],1)==.5
    print('Gaussian coupling controls passed')
def main():
    controls()
    overlap()
    trials=dict(np.load('../trials.npz'))
    cal=[['train','test','fold','A95km','SE95km','truth','neither','both','single','accuracy_single']]
    caps=[['model','fold','sigma','empirical_mixture_cap']]
    for tr,te in [('native','native'),('coarse','coarse'),('coarse','daily'),('coarse','spatial'),('coarse','native'),('native','coarse'),('native','extra10'),('native','rk4'),('native','ellipsoid')]:
        for fold in range(4):
            a=trials[tr][:2,fold*1024:fold*1024+512]
            b=trials[te][:2,fold*1024+512:(fold+1)*1024]
            cal.append([tr,te,fold,*calibration(a,b)])
            if tr==te:
                for sd in [1,5,10,20,50,100]:
                    caps.append([tr,fold,sd,cap(*plain(a),sd)])
        print(tr,te,np.round(np.mean([row[3:] for row in cal[-4:]],axis=0),4))
    for key in ['native','coarse']:
        print(key,'caps',np.round(np.array([r[3] for r in caps[1:] if r[0]==key]).reshape(4,6).mean(0),5))
    write('acceptance',cal);write('cap',caps)
if __name__=='__main__':main()
