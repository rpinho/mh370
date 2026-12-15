"""Use the third-party proxy table's three ground vectors as additional prescribed waypoints.
No timing or frequency targets are used to determine any motion parameter.
"""
import early as e
from scipy.optimize import root
import numpy as np
def check():
    old=e.knots
    e.knots=np.array([0.,195.,295.,354.])
    b=np.array([285.,296.,360.,296.])
    v=np.array([516.,498.,498.,498.])
    rows=[]
    for h in e.heights:
        route=e.Path(.25)
        def miss(z):return route(b,v,h,z)[1]
        solve=root(miss,[0.,0.]);assert solve.success
        for shift in [np.zeros(2),solve.x]:
            r,z,p=route(b,v,h,shift)
            f=e.bfo(p,h,e.basis(e.clock)@b,e.basis(e.clock)@v)-e.col('freq_Hz')
            rows.append(dict(height=h,e_nm=shift[0],n_nm=shift[1],shift_nm=e.length(shift),proxy_nm=e.length(z),
                peak=max(abs(r[e.R]/e.width[e.R])),turn=max(1.5*abs(np.diff(b)/np.diff(e.knots))),
                **{'t'+str(i):value for i,value in enumerate(r)},**{'f'+str(i):value for i,value in enumerate(f)}))
    e.knots=old
    e.save('external',rows)
if __name__=='__main__':check()
