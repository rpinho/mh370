"""Integrate a banked approach backward from the first final transmission."""
from signals import *
def preturn(q,x,y,deg=4.,beta=27.,seconds=30.,end=-5.,off=120.,roll=10.,step=2):
    g1,gd=epochs(q,calibrate(q))(0)
    plateau=deg*D
    span=2*(g1-plateau)/gd
    assert 0<span<off-12 and -off<=end-seconds-2*roll and end<=0
    def angle(t):
        if t>=-span:
            u=1+t/span
            return plateau+(g1-plateau)*u*u,gd*u
        u=max(0,min(1,(off+t)/12))
        return plateau*u*u*(3-2*u),plateau*6*u*(1-u)/12
    def bank(t):
        u=max(0,min(1,(end-t)/roll,(t-end+seconds+2*roll)/roll))
        return beta*D*(1-m.cos(m.pi*u))/2
    def motion(t,y):
        h,v,chi,e,n=y
        g,dg=angle(t)
        phi=bank(t)
        lift,cl,drag=aero(q,h,v,g,dg,phi)
        return [-v*m.sin(g),G*(m.sin(g)-drag),G*lift*m.sin(phi)/(v*m.cos(g)),
             q.east+v*m.cos(g)*m.sin(chi),q.north+v*m.cos(g)*m.cos(chi)]
    r=solve_ivp(motion,[0,-off],[q.h,q.tas*K,q.heading*D,0.,0.],method='DOP853',
                atol=1e-7,rtol=1e-9,max_step=step,dense_output=True)
    assert r.success
    h,v,chi,e,n=r.y[:,-1]
    ve=q.east+v*m.sin(chi)
    vn=q.north+v*m.cos(chi)
    tt=np.linspace(0,-off,1+int(off/.5))
    hh,vv,psi,ee,nn=r.sol(tt)
    xx,yy=walk(x,y,np.r_[ee,e+ve*np.linspace(0,off-PREV,501)],np.r_[nn,n+vn*np.linspace(0,off-PREV,501)],np.r_[hh,np.full(501,h)])
    bto,bfo,_,_=obs(-PREV,xx,yy,h,ve,vn,0)
    return [xx,yy,h,v/K,chi/D,bto,bfo,cas(h,v)],r,angle,bank
