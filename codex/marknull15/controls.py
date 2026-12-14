from model import *
from pyproj import Transformer
N=8192
rng=np.random.default_rng(304215)
geodetic=Transformer.from_crs(4979,4978,always_xy=True)
def ecef(lon,lat,h):
    return np.stack(geodetic.transform(lon/DEG,lat/DEG,h),axis=-1)
def independent(loc,sat):
    lon,lat,h,v,u=loc
    P,V=sat
    east=np.stack([-np.sin(lon),np.cos(lon),np.zeros_like(lon)],axis=-1)
    up=np.stack([np.cos(lon)*np.cos(lat),np.sin(lon)*np.cos(lat),np.sin(lat)],axis=-1)
    north=np.cross(up,east)
    vel=v.real[:,None]*north+v.imag[:,None]*east
    look=unit(P-ecef(lon,lat,h))
    corr=unit(IDEAL-ecef(lon,lat,np.zeros_like(h)))
    return 112+U*((look*(vel+up*u[:,None]-V)).sum(axis=-1)-(corr*vel).sum(axis=-1))-D*np.dot(V,unit(P-GS))
def main():
    count=bad=0
    for name,p in archive():
        lon,lat,h=recover(p).T
        assert np.max(abs(lon*2**17-np.round(lon*2**17)))<1e-7
        assert np.max(abs(lat*2**18-np.round(lat*2**18)))<1e-7
        flat=p[:,0]*2**17/111120/np.cos(37*DEG)
        bad+=int((abs(flat-np.rint(flat))>1e-6).sum())
        count+=len(flat)
    print('Lattice recovered',count,'fixed-cosine disagreement',bad)
    assert (count,bad)==(15669,15659)
    for epoch in (0,1):
        t=-30.584+epoch*DT
        u=t/-600
        p=P0*(1-u)**2*(1+2*u)+PM*u*u*(3-2*u)-600*(V0*u*(1-u)**2-VM*u*u*(1-u))
        v=6*u*(1-u)*(PM-P0)/(-600)+V0*(1-u)*(1-3*u)+VM*u*(3*u-2)
        assert np.max(abs(p-state(epoch,'hermite')[0]))<1e-7
        assert np.max(abs(v-state(epoch,'hermite')[1]))<1e-8
    time=rng.uniform(185,315,N)
    angle=rng.uniform(-PI,PI,N)
    pp=path('s1','wgs',time)
    for sign in (False,True):
        dest=place(pp,'wgs',sites['671'],angle,sign)
        lon,lat,h,v,up=dest
        delta,turn=inv(sites['671'],lon/DEG,lat/DEG)
        move=delta*np.exp(-1j*angle)
        vel=v/turn*np.exp(-1j*angle)
        assert np.max(abs((move.conj() if sign else move)-pp[0]))<1e-6
        assert np.max(abs((vel.conj() if sign else vel)-pp[2]))<1e-7
        for epoch in (0,1):
            for o in ORBITS:
                sat=state(epoch,o)
                assert np.max(abs(sum(radio(dest,sat)[:3])-independent(dest,sat)))<1e-8
    # Check velocity transport sign against finite-difference relocation on WGS84.
    loc=recover(base)[-1,:2]
    orig=place(pp,'wgs',loc,np.zeros_like(time),False)
    lon,lat,h,v,up=orig
    lon2,lat2,_=W.fwd(lon/DEG,lat/DEG,np.angle(v)/DEG,abs(v)*.01)
    offset2,turn=inv(loc,lon2,lat2)
    dest=place(pp,'wgs',sites['nom'],angle,False)
    nextp=place((offset2,h,pp[2],up),'wgs',sites['nom'],angle,False)
    az,_,dist=W.inv(dest[0]/DEG,dest[1]/DEG,nextp[0]/DEG,nextp[1]/DEG)
    true=dist*np.exp(1j*DEG*az)/.01
    assert np.max(abs(true-dest[3]))<.001
    assert np.quantile(abs(true-np.exp(1j*angle)*pp[2]),.9)>.01
    print(N,'WGS84 relocated derivative maximum residual m/s',round(np.max(abs(true-dest[3])),8))
    print(N,'mirror and no-mirror inverse transport, independent ECEF projection and both orbit controls passed')

if __name__=='__main__':main()
