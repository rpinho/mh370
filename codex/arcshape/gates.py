from glide import *
from scipy.integrate import quad
def test():
    r=np.random.default_rng(5094)
    err=[];neg=[]
    theta=r.uniform(-4,4,4096)
    for inc in theta:
        a=r.uniform(45,250);b=r.uniform(a+15,480)
        q=Model(shift=inc,begin=a,finish=b)
        assert ramp(q,a)==(0.,0.) and ramp(q,b)==(inc*D,0.)
        t=r.uniform(a,b)
        x,y=ramp(q,t)
        v=quad(lambda u:ramp(q,u)[1],a,t)[0]
        d=(ramp(q,t+.00001)[0]-ramp(q,t-.00001)[0])/.00002
        err.append(max(abs(v-x),abs(d-y)))
        neg.append(quad(lambda u:ramp(q,u)[1],a,b)[0])
    false=np.count_nonzero(np.abs(r.permutation(theta)*D-neg)<1e-10)
    assert false<=10 and max(err)<1e-8
    print(len(err),max(err),false)
    for q in (Model(begin=32),Model(finish=68)):
        try:ramp(q,44)
        except ValueError:continue
        raise AssertionError
if __name__=='__main__':test()
