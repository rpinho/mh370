"""Analytic necessary satellite projection bounds. SI units."""
import numpy as np
from numpy.linalg import norm
C=299792458.
U=1646652500./C
D=3615152500./C
G=np.array([-2368800.,4881100.,-3342000.])
I=42164000*np.array([np.cos(np.deg2rad(64.5)),np.sin(np.deg2rad(64.5)),0.])
P=np.array([18178400.,38050800.,390500.])
V=np.array([1.5,-1.58,-83.21])
GAP=8.027
MAXALT=16000
MOVE=4000
def states():
    T=-600.
    delta=np.array([18177500.,38051700.,440000.])-(P+T*V)
    dv=np.array([1.6,-1.51,-81.88])-V
    # Acceleration coefficients of a cubic satisfying both endpoint states.
    a=(3*delta-T*dv)/T**2
    b=(T*dv-2*delta)/T**3
    return [[(P+t*V+w*(a*t*t+b*t**3),V+w*(2*a*t+3*b*t*t))
            for t in (-30.584,-30.584+GAP)] for w in [0,1]]
def cone(tol=570):
    low=[];high=[];bias=[];delta=[];rlow=[];gs=[];diff=[];lat_check=[]
    R0=6356000.;R1=6395000.
    for pair in states():
        (s,v),(z,u)=pair
        assert norm(z-s)<800 and norm(u-v)<.03
        assert abs(norm(z-G)-norm(s-G))<800
        r0=(18400+495679)*C*0.5e-6-norm(s-G)
        # Include a 4 km separation and satellite motion at the later epoch.
        rl,rh=r0+np.array([-1,1])*(tol*C*.5e-6+5000)
        for s,v in pair:
            n=norm(s);r=norm(s-G)
            rlow.append(rl);gs.append(r)
            assert norm(v)<85
            # geocentric radial dot actual satellite direction
            low.append((n*n-rh*rh-R1*R1)/(2*rh*R1)-.0035)
            high.append((n*n-rl*rl-R0*R0)/(2*rl*R0)+.0035)
            # cosine between position vector and satellite vector
            lat_check.append((n*n+R0*R0-rh*rh)/(2*n*R1)-abs(s[2])/n-.0035)
            # cos angle q between S and the line of sight,
            # decreasing in r for r < sqrt(n^2-R^2).
            assert rh**2<n*n-R1*R1
            q0=(n*n+rh*rh-R1*R1)/(2*n*rh)
            q1=(n*n+rl*rl-R0*R0)/(2*n*rl)
            assert 0<q0<q1<1
            parallel=v@s/n
            perp=norm(v-parallel*s/n)
            base=112-D*(v@(s-G))/r
            width=U*perp*np.sqrt(1-q0**2)
            bias.extend([base-U*parallel*q+j*width for q in (q0,q1) for j in [-1,1]])
            # Direction difference limited by unnormalized perturbation.
            e=norm(s-I)+MAXALT
            delta.append(e/np.sqrt(rl*(rl-e)))
    LOS=4800/min(rlow)
    ideal_los=4000/(min(rlow)-420000.)
    assert min(lat_check)>.6
    # 4 km geodetic ground path length, tilt, longitude change.
    tilt=MOVE/6300000.
    east=tilt/.60
    horizontal=np.hypot(east,tilt+east)
    diff_bias=U*(.03+85*LOS)+D*(.03+85*800/min(gs))
    return dict(eta_min=min(low)-1e-6,eta_max=max(high)+1e-6,
                bias_min=min(bias)-.01,bias_max=max(bias)+.01,
                delta=max(delta)+1e-6,
                d_eta=LOS+tilt+1e-6,d_bias=diff_bias+.01,
                d_delta=LOS+ideal_los+horizontal*max(delta)+1e-6,
                cos_lat_min=min(lat_check),range_min_m=min(rlow))
if __name__=='__main__':print(cone())
