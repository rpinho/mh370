"""Necessary energy and roll constraints on the quick impact hypothesis."""
from signals import *
from itertools import product
def bound(cas_kt,mach,cl,n,q=Model()):
    # CAS is subsonic. Max dynamic pressure under the cap occurs at sea level.
    M0=cas_kt*K/340.294
    x=.7*101325*M0*M0*q.area/(q.mass*G)
    cross=n/cl
    def drag(y):
        return q.cd0*y+q.k*min(cl*cl*y,n*n/y)
    dragmax=max(drag(x),drag(min(cross,x)))
    vmax=mach*340.3
    terminal=(cas_kt*K)**2/(2*G)
    max_rate=dragmax*vmax
    h2=9412.808896
    v2=473*K
    # Lower bound on energy to dissipate with horizontal velocity preserved at t=0.
    return dict(KCAS=cas_kt,Mach=mach,CL=cl,n=n,cd0=q.cd0,k=q.k,x_max=x,dmax=dragmax,
        speed_mps=vmax,terminal_energy_m=terminal,max_loss_m_88=max_rate*88,max_h2_rest_m=terminal+max_rate*88,
        time_9413_rest_s=(h2-terminal)/max_rate,time_9413_s=(h2+v2*v2/(2*G)-terminal)/max_rate,
        required_drag_for_9413=(h2+v2*v2/(2*G)-terminal)/(vmax*88))
if __name__=='__main__':
    rows=[bound(*p) for p in [(330,.89,1.2,2),(330,.89,1.2,2.5),(330,.85,1.2,2),
        (350,.90,1.2,2.5),(400,.95,1.2,2.5),(330,.89,1.2,2,Model(cd0=.024,k=.047))]]
    for r in rows:
        print(np.round(list(r.values()),4))
    save('bounds',rows)
    assert rows[0]['max_h2_rest_m']<6800
    # A useful instantaneous lower bound on starting bank if turns held at constant speed.
    for omega in [2.,3.,4.]:
        u=473*K
        angle=m.atan(u*omega*D/G)/D
        print('turn',omega,'level bank',angle,'load',m.hypot(1,u*omega*D/G),'roll-in at 6 deg/s',angle/6)
