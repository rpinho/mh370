from dynam import *
def run():
    rng=np.random.default_rng(50103)
    N=4096
    y=rng.uniform([100.,120.,0.,-.1,-.9,0.],[10000.,220.,2*np.pi,2.,-.3,10000.],(N,6))
    a,u,b=rng.uniform([0,-.02,-.25],[.22,.02,.25],(N,3)).T
    dy,load=zip(*(evalstate(row,k,l,m) for row,k,l,m in zip(y,a,u,b)))
    dy=np.array(dy);load=np.array(load)
    balance=G*dy[:,0]+y[:,1]*dy[:,1]+dy[:,5]
    z=np.cos(a)-load[:,0]*np.cos(b)
    assert abs(balance).max()<1e-10 and np.max(abs(z*G/y[:,1]-u))<1e-12
    assert np.max(abs(dy[:,2]-np.tan(b)*(G/y[:,1]-u/np.cos(a))))<1e-12
    # WGS84 equator, eastbound tangent, altitude fixed. Instantaneous geodesic velocity.
    y[:,2]=np.pi/2;y[:,4]=0.
    rates=np.array([evalstate(r,0.,0.,0.)[0] for r in y])
    seconds=rng.uniform(50,510,N)
    out=(y[:,3]+seconds*rates[:,3])/d
    truth=g.fwd(y[:,3]/d,y[:,4],np.full(N,90.),seconds*y[:,1]*g.a/(g.a+y[:,0]))[0]
    err=g.inv(out,y[:,4],truth,y[:,4])[2]
    neg=g.inv(out,y[:,4],rng.permutation(truth),y[:,4])[2]
    neg2=g.inv(out,y[:,4],truth+.004,y[:,4])[2]
    assert max(err)<1e-5 and sum(neg<2)<10 and min(neg2)>440
    print('gates',N,max(err),max(abs(balance)),sum(neg<2),sum(neg2<2))
if __name__=='__main__':run()
