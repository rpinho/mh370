"""Independent overlap approximation via integrating both discretized training densities."""
import numpy as np
from scipy.special import ndtr
from classify import plain,write
def mass(x,edges,s):
    return np.diff(ndtr((edges[:,None]-x)/s),axis=0)
def compare(a,s,div=10):
    # Grid of 1/10 sigma. Integrate exact mass in each cell. Coarsening cannot improve Bayes accuracy.
    step=s/div
    c=np.min(a,axis=(0,1))-7*s; d=np.max(a,axis=(0,1))+7*s
    x,y=[np.arange(i,j+step,step) for i,j in zip(c,d)]
    def density(p):
        return mass(p[:,0],x,s)@mass(p[:,1],y,s).T/len(p)
    A=density(a[0]);B=density(a[1])
    assert 0<=np.min(A) and 0<=np.min(B)
    assert min(A.sum(),B.sum())>1-1e-10
    return np.minimum(A,B).sum(),np.maximum(A,B).sum()/2
def main():
    cases=np.load('../trials.npz')['native'][:2,:4096].reshape(2,4,1024,2)
    cases=plain(cases)
    out=[['fold','sigma','upper_overlap_grid','lower_empirical_bayes','upper_empirical_bayes']]
    # Apply 1D midpoint quadrature bounds to absolute difference and signed density on each axis
    eps=1.5*np.exp(-.5)/np.sqrt(2*np.pi)/100+1e-10
    for k in range(4):
        for s in [1,5,10,20,50,100]:
            overlap,lb=compare(cases[:,k,:512],s)
            assert 1-1e-10<overlap/2+lb<=1+1e-10
            out.append([k,s,overlap,lb,min(1.,lb+eps)])
    a=np.zeros((2,512,2));a[1,:,0]=10
    assert abs(compare(a,10)[1]-ndtr(.5))<1e-9
    for d in np.arange(.05,6,.09):
        a[1,:,0]=d
        low=compare(a[:,:1,:],1)[1]
        assert low-1e-10<=ndtr(d/2)<=low+eps
    print('averages over four folds',np.round(np.array(out[1:]).reshape(4,6,-1).mean(0)[:,1:],5))
    write('grid',out)
if __name__=='__main__':main()
