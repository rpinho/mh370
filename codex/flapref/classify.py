"""Noise is hypothetical. Accuracy reported only against assigned release labels."""
import csv, numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.distance import cdist
from solve import G,checked,root,origins
R=6371.
def chord(z):
    x,y=np.deg2rad(z).T
    return R*np.stack([np.cos(y)*np.cos(x),np.cos(y)*np.sin(x),np.sin(y)],axis=1)
def geo(a,b):
    return G.inv(a[:,0],a[:,1],b[:,0],b[:,1])[2]/1000
def near(a,b):
    """Spherical chord nearest and guaranteed WGS84 nearest in a class."""
    t=cKDTree(chord(a));p=chord(b)
    d,i=t.query(p)
    radius=R*2*np.arcsin(d/(2*R))*1.005/.994+1e-8
    candidates=t.query_ball_point(p,radius)
    idx=np.repeat(np.arange(len(b)),[len(k) for k in candidates])
    j=np.concatenate(candidates)
    true=geo(a[j],b[idx])
    k=np.full(len(b),np.inf)
    np.minimum.at(k,idx,true)
    assert np.all(np.isfinite(k)) and np.all(k>=.994*d-1e-8)
    return d,k
def meanacc(y,p):return float(np.mean((y==p).astype(float)+.5*(p==-1)))
def binary(x):
    q=np.sign(x[0]-x[1]);return np.where(q==0,-1,q>0)
def knn(train,test):
    n=len(train[0]);m=len(test[0])
    y=np.repeat([0,1],m)
    ds,gs=np.stack([near(x,test.reshape(-1,2)) for x in train],1)
    raw=binary(ds);pred=binary(gs)
    tree=cKDTree(chord(train.reshape(-1,2)))
    nearest=tree.query(chord(test.reshape(-1,2)),k=11)[1]
    assert np.all((nearest[:,0]//n==raw)|(raw==-1))
    k11=(nearest//n).sum(1)>5
    # Empirical class-pooled LOO support scale
    limit=np.quantile(tree.query(tree.data,k=2)[0][:,1],.95)
    sel=ds.min(0)>limit
    valid=pred!=-1
    assert valid.all() or np.max(abs(gs[0,~valid]-gs[1,~valid]))<1e-9
    return [meanacc(y,raw),meanacc(y,pred),np.sum(raw!=pred),meanacc(y,k11),*(meanacc(y[y==i],pred[y==i]) for i in [0,1]),np.mean(sel),np.median(gs.min(0))]
def plain(x):
    orig=np.zeros(x.shape)
    orig[...,0],orig[...,1]=90,-35
    a,_,d=G.inv(orig[...,0],orig[...,1],x[...,0],x[...,1])
    return np.stack([np.sin(np.deg2rad(a)),np.cos(np.deg2rad(a))],axis=-1)*(d[...,None]*.001)
def noise_score(train,test,noise,sigma):
    z=(test+noise*sigma).reshape(-1,2)
    y=np.repeat([0,1],len(test[0]))
    def values(a):
        d=cdist(a,z,metric='sqeuclidean')
        return np.min(d,axis=0),np.logaddexp.reduce(-d/(2*sigma**2),axis=0)
    nearest,lp=np.stack([values(v) for v in train],1)
    nn=meanacc(y,binary(nearest));lik=meanacc(y,binary(-lp))
    # empirical plug-in overlap for equal mixture of kernels
    belief=np.exp(-np.logaddexp(0,abs(lp[0]-lp[1])))
    return np.array([nn,lik,2*np.mean(belief)])
def controls():
    rng=np.random.default_rng(77330)
    train=rng.normal(size=(2,512,2))
    data=rng.normal(size=(2,4096,2))
    jitter=rng.normal(size=data.shape)
    val=noise_score(train,data,jitter,1)
    assert abs(val[1]-.5)<.03
    a=train.copy();b=data.copy()
    a[1]+=12;b[1]+=12
    pos=noise_score(a,b,jitter,1)
    assert min(pos[:2])>.999 and pos[2]<.01
    # Geodesic reference vs independently brute-forced global and local
    for scale in [1,100]:
        x=rng.uniform(-1,1,(71,2))*[1,.85]*scale
        y=rng.uniform(-1,1,(4096,2))*[1,.85]*scale
        d=geo(np.tile(x,(len(y),1)),np.repeat(y,len(x),axis=0)).reshape(len(y),-1).min(1)
        assert np.allclose(d,near(x,y)[1],atol=1e-10,rtol=0)
    print('8192 noise controls iid, positive',val.round(5),pos.round(5),'; 8192 exact global and local ellipsoid NN verified')
def write(path,out):
    with open(path+'.csv','w') as f:
        w=csv.writer(f,lineterminator='\n')
        for row in out:
            w.writerow([round(float(v),6) if isinstance(v,(np.number,float)) else v for v in row])
def main():
    controls()
    orig=checked(root/'src/disks.npy','a7436bf9fbb48bb13c8232df5115c2d6cb8f415dcc6d44dad860b503e22f5149')[0,:,1,:2,:,:2]
    for k in range(4):
        check=knn(orig[0,:,::2],orig[k,:,1::2])
        assert check[0]==[1, .984375,.5498046875,.6923828125][k],check
        print('original train coarse eval',k,np.round(check[:7],5))
    t={k:v[:,:4096] for k,v in np.load('../trials.npz').items()}
    trials=[('coarse','coarse'),('coarse','daily'),('coarse','spatial'),('coarse','native'),('native','native'),('native','coarse'),('native','extra10'),('native','rk4'),('native','ellipsoid'),('start','start')]
    scores=[['trained','test','fold','n','chord','geodesic','differ','knn11','A','SE','outside','median_km']]
    noise=[['trained','test','fold','sigmakm','nearest','kernel','overlap_if_matched']]
    full=[['trained','test','fold','six','A','SE','12062','ref','south','north']]
    tangent={key:plain(z) for key,z in t.items()}
    # disjoint train and test; split indices shared across scenarios to prevent index crossover
    for fit,test in trials:
        for fold in range(4):
            tr=slice(1024*fold,1024*fold+512)
            te=slice(1024*fold+512,1024*(fold+1))
            a=t[fit][:,tr];b=t[test][:,te]
            scores.append([fit,test,fold,512,*knn(a[:2],b[:2])])
            y=np.repeat(np.arange(6),512)
            gt=np.stack([near(aa,b.reshape(-1,2))[1] for aa in a])
            yhat=np.argmin(gt,axis=0)
            full.append([fit,test,fold,meanacc(y,yhat),*[meanacc(y[y==k],yhat[y==k]) for k in range(6)]])
            if (fit,test) in [('native','native'),('coarse','native'),('native','coarse'),('coarse','coarse'),('native','extra10'),('start','start')]:
                u=tangent[fit][:2,tr];v=tangent[test][:2,te]
                eps=np.random.default_rng(1951+fold).normal(size=v.shape)
                for sd in [1,5,10,20,50,100]:
                    x,z,o=noise_score(u,v,eps,sd)
                    noise.append([fit,test,fold,sd,x,z,o if fit==test else ''])
        scores.append([fit,test,4,2048,*knn(t[fit][:2,:2048],t[test][:2,2048:])])
        print(fit,test,np.round(np.mean([r[4:] for r in scores[-5:-1]],axis=0),5),'six',np.round(np.mean([r[3:] for r in full[-4:]],axis=0),4),flush=True)
    for fit,test in trials:
        tab=[r for r in noise[1:] if r[:2]==[fit,test]]
        if tab:print(fit,test,'positive sigma',np.round(np.mean(np.array([row[4:(7 if fit==test else 6)] for row in tab]).reshape(4,6,-1),axis=0),4))
    write('scores',scores);write('noise',noise);write('full',full)
if __name__=='__main__':main()
