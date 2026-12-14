"""Supplementary C3 witnesses with continuous, piecewise linear jerk."""
from fit import *

def smooth(site,width,mode="jerk"):
    t,ints=mesh(32,False)
    count=4*len(t)+1
    equality=[]
    inequalities=[]
    rhs=[]
    def constrain(pairs,b):
        idx=len(rhs)
        for j,v in pairs:inequalities.append((idx,j,v))
        rhs.append(b)
    for i,s in enumerate(np.diff(t)):
        j=4*i
        for d,weights in enumerate([
              (1.,s,s*s/2,s**3/8,s**3/24),
              (0.,1.,s,s*s/3,s*s/6),
              (0.,0.,1.,s/2,s/2)]):
            for k,w in zip([j,j+1,j+2,j+3,j+7],weights):
                equality.append((i*3+d,k,-w))
            equality.append((i*3+d,j+4+d,1.))
    # Each quadratic acceleration stays in its three Bernstein control values.
    for k in [1,-1]:
        for i in range(len(t)):
            constrain([(4*i+2,k)],5.9999)
            if mode=='jerk':
                constrain([(4*i+3,k),(count-1,-1)],0.)
            elif i<len(t)-1:
                constrain([(4*i+7,k),(4*i+3,-k),(count-1,-(t[i+1]-t[i]))],0.)
            if i<len(t)-1:
                constrain([(4*i+2,k),(4*i+3,k*(t[i+1]-t[i])/2)],5.9999)
        for j in ints:
            constrain([(4*np.searchsorted(t,j),k)],k*(base[j,2]-ref(j))+width*.3048)
    if site:
        d,p,q=coefficients(site)
        a,b=np.searchsorted(t,times)
        constrain([(4*a+1,-p),(4*b+1,-q)],d-70*(p+q)-132.002)
    cost=np.zeros(count);cost[-1]=1.
    A=matrix(equality,count)
    opt=linprog(cost,A_eq=A*4096,b_eq=np.zeros(A.shape[0]),A_ub=matrix(inequalities,count),b_ub=rhs,
        method='highs-ds',bounds=(None,None),options={'dual_feasibility_tolerance':1e-9,'primal_feasibility_tolerance':1e-9})
    assert opt.success
    Y=opt.x[:-1].reshape(-1,4)
    # Independent full-state convolution by two-node Gauss quadrature, exact
    # for cubic products on each individual interval.
    node=np.array([.5-.5/np.sqrt(3),.5+.5/np.sqrt(3)])
    xs=t[:-1,None]+np.diff(t)[:,None]*node
    us=Y[:-1,3,None]*(1-node)+Y[1:,3,None]*node
    independent=[]
    for i,end in enumerate(t):
        elapsed=end-t[0]
        dt=end-xs[:i]
        area=us[:i]*np.diff(t)[:i,None]*.5
        independent.append([sum(Y[0,k]*elapsed**(k-d)/factorial(k-d) for k in range(d,3))+
                np.sum(area*dt**(2-d)/factorial(2-d)) for d in range(3)])
    independent=np.array(independent)
    error=np.max(abs(Y[:,:3]-independent))
    assert error<1e-6
    h=independent[:,0]+ref(t)
    v=independent[:,1]-70
    a=independent[:,2]
    peak=np.max(abs(np.r_[a,a[:-1]+np.diff(t)*Y[:-1,3]/2]))
    assert peak<6
    feet=np.max(abs(h[np.searchsorted(t,ints)]-base[ints,2]))/.3048
    assert feet<width+1.e-6
    drop=np.nan
    if site:
        m=np.searchsorted(t,times)
        drop=check_drop(site,h[m],v[m])
        assert drop>132
    J=Y[:,3]
    nonzero=J[np.abs(J)>1.e-5]
    changes=int(np.sum(nonzero[:-1]*nonzero[1:]<0))
    summary=dict(site=site or 'baseline',width_ft=width,objective=mode,peak_jerk=max(abs(J)),
        peak_snap=max(abs(np.diff(J)/np.diff(t))),sign_changes=changes,
        acceleration_envelope=peak,full_drop=drop,height_error_ft=feet,quadrature_error=error)
    rows=[dict(objective=mode,site=site or 'baseline',width_ft=width,time=tt,h=hh,vv=vv,a=aa,jerk=jj)
            for tt,hh,vv,aa,jj in zip(t,h,v,a,Y[:,3])]
    return summary,rows

if __name__=='__main__':
    outputs=[smooth(site,width,mode) for mode in ["jerk","snap"] for width in [0.,.49] for site in [None,*sites]]
    save('smooth.csv',[s[0] for s in outputs])
    save('smooth_curves.csv',sum([s[1] for s in outputs],[]))
