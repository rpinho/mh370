from tide import *
def physics(c,sign=-1,us=1,vs=1):
    i=cons.index(c)
    omega=2*np.pi*const.freq[idx[i]]/3600
    u,v=(grid[:,:,i,j] for j in [0,1])
    z=constants(c+'z')
    if sign==1: u,v,z=u.conj(),v.conj(),z.conj()
    u=us*u
    v=vs*v
    phi=np.deg2rad(lat[:,None])
    cor=2*7.292115e-5*np.sin(phi)
    d=6371000*np.pi/(180*8)
    ay,ax=np.gradient(-9.81*z,d)
    ax/=np.cos(phi)
    ax0=1j*omega*u-cor*v
    ay0=1j*omega*v+cor*u
    # Center both components over valid interior nodes to reduce the nearly uniform generating gradient.
    mask=np.isfinite(ax+ay+ax0+ay0)
    mask[[0,-1],:]=False
    mask[:,[0,-1]]=False
    def center(a):
        vals=a[mask]
        return vals-vals.mean()
    lhs=np.r_[center(ax0),center(ay0)]
    rhs=np.r_[center(ax),center(ay)]
    return mask.sum(),np.linalg.norm(lhs-rhs)/np.linalg.norm(rhs),np.vdot(lhs,rhs).real/(np.linalg.norm(lhs)*np.linalg.norm(rhs))
if __name__=='__main__':
    for c in ('m2','s2','k1','o1'):
        for sign,us,vs in [(-1,1,1),(1,1,1),(-1,1,-1),(-1,-1,1)]:
            print(c,sign,us,vs,physics(c,sign,us,vs))
