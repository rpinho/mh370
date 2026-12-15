"""Baseline constant altitude, bearing and speed sweeps, and start-offset sensitivity."""
from early import *
from scipy.optimize import minimize
def straight(b,v,h,shift=(0,0)):
    x,y=move(rad,shift)
    az=np.radians(b)[:,None]
    t=np.r_[clock,354.]
    ds=v[:,None]*k*t
    de=ds*np.sin(az);dn=ds*np.cos(az)
    yy=np.radians(y)
    # Constant local heading. Single midpoint over each interval of at most 363 s.
    m=yy+dn/12680000
    for i in range(3):
        q=1-e2*np.sin(m)**2
        dy=dn/(a*(1-e2)/q**1.5+h);m=yy+.5*dy
    dx=de/((a/np.sqrt(q)+h)*np.cos(m))
    xx=x+np.degrees(dx);y1=y+np.degrees(dy)
    p=np.array([xx[:,:-1],y1[:,:-1]])
    return bto(p,h)-obs,g.inv(np.full(len(b),proxy[0]),np.full(len(b),proxy[1]),xx[:,-1],y1[:,-1])[2]/1852
def sweep():
    b,v=np.meshgrid(np.arange(270,340.01,.25),np.arange(440.,551.,2.));b=b.ravel();v=v.ravel()
    out=[]
    for h in heights:
        r,d=straight(b,v,h)
        z=np.max(abs(r[:,R]/width[R]),axis=1)
        for radius in (1000,2):
            for bound in [1.,2.]:
                p=(z<=bound)&(d<=radius)
                low=lambda a:min(a[p],default='')
                high=lambda a:max(a[p],default='')
                out.append(dict(h=h,proxy_limit_nm=radius,limit=bound,count=int(sum(p)),total=len(b),
                    min_bearing=low(b),max_bearing=high(b),min_kt=low(v),max_kt=high(v),min_proxy_nm=low(d),max_proxy_nm=high(d)))
    save('straight',out)
def offsets():
    out=[]
    precise=Path(.25)
    for h in heights:
        for bearing,speed in [(285.,516.),(296.,498.)]:
            def delta(z):
                return precise(np.repeat(bearing,6),np.repeat(speed,6),h,z)
            def constraints(z):
                residual=delta(z)[0][R]/width[R]
                return np.r_[2-residual,2+residual]
            a=minimize(lambda z:z@z,[0.,0.],constraints={'type':'ineq','fun':constraints},
                    method='SLSQP',options={'ftol':1e-8,'eps':1e-4,'maxiter':80})
            z=a.x
            assert min(constraints(z))>-.001
            ex=root(lambda u:delta(u)[1],[0.,0.])
            assert ex.success
            out.append(dict(h=h,bearing=bearing,kt=speed,best_e_nm=z[0],best_n_nm=z[1],offset_near_min_nm=length(z),
                proxy_miss_nm=length(delta(z)[1]),exact_proxy_required_nm=length(ex.x),exact_proxy_Rmax=max(abs(delta(ex.x)[0][R]/width[R]))))
    save('offsets',out)
if __name__=='__main__':
    from scipy.optimize import root
    sweep();offsets()
