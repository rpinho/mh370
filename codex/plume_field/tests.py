import plume as m
from plume import *
def test():
    rng=np.random.default_rng(975)
    n=4096
    p=np.column_stack([rng.uniform(87,96,n),np.zeros(n)])
    k=np.column_stack([rng.uniform(0,.03,n),np.zeros(n)])
    old=tr.c;w=R['R1']
    try:
        R['R1']=lambda a:np.column_stack([5+.005*a[:,0],np.zeros(len(a))])
        tr.c=lambda a:np.column_stack([.3-.001*a[:,0],np.zeros(len(a))])
        h=(end-start)*3600
        tt=(end+start)/2
        d=h*(.3-.001*tt+(5+.005*tt)*k[:,0])
        truth=p.copy();truth[:,0]+=np.degrees(d/6378137)
        for geo in [False,True]:
            q=run('R1',p,k,h=12,geo=geo)
            def hits(z):return np.sum(1000*tr.dist(q,z)<1)
            labels=truth[rng.permutation(n)]
            print(geo,hits(truth),hits(labels),hits(truth+[0,.1]))
            assert hits(truth)==n and hits(labels)<.01*n and hits(truth+[0,.1])==0
            back=run('R1',q,k,end,start,h=12,geo=geo)
            assert np.max(1000*tr.dist(back,p))<1
        k[:,0]=0;k[:,1]=.005
        assert np.max(velocity(30,p,k)[:,1])<0
        pts=move(p,rng.normal(0,5000,p.shape))
        delta=offset(p,pts)
        assert np.max(tr.dist(move(p,delta),pts))<1.e-8
    finally:
        R['R1']=w;tr.c=old
    pt=np.array([[91.1,-34.7],[92.1,-35.]])
    a=run('R1',pt,np.array([[.012,0],[.012,0]]),h=.5)
    b=run('R1',pt,np.array([[.012,0],[.012,0]]),h=.125,geo=True)
    print('held-out point differences in metres',1000*tr.dist(a,b))
    assert np.max(tr.dist(a,b))<.01
if __name__=='__main__':test()
