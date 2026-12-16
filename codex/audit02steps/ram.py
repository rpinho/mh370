"""Referee: independent solver (PyRAM split-step Pade) on the Study 02 environment, same seabed rule
(c_b 2800 m/s where h<=3500 m else 1800, 0.5 dB/lambda, no density contrast), 5 Hz, real minus flat-5000 m."""
import sys,json,numpy as np
A='./'
import acoustic_stresstest as a
from pyram.PyRAM import PyRAM
pts=json.load(open(A+'acoustic_stresstest.json'))['test1_source_depth_and_clipping_audit']
env=a.CompositeOceanEnv(A+'gmrt_sio_ha01_ha08s_med.nc',A+'gmrt_314s_326s_high.nc',A+'woa18_march_io.npz')
def tl(t,h,zs,zr,dr,dz,npade,rho=1.0):
    r=t['r_km']*1000.;z=t['z_grid'];c=t['c_zr']
    cb=np.where(h<=3500.,2800.,1800.)[None,:]
    pr=PyRAM(5.,zs,zr,z.astype(float),r.astype(float),c.astype(float),np.array([0.]),r.astype(float),cb.astype(float),np.full_like(cb,rho,dtype=float),np.full_like(cb,.5,dtype=float),np.c_[r,h],
             np=npade,zmplt=zr+60.,ndz=1,ndr=1,rmax=float(r[-1]),c0=1490.,dr=dr,dz=dz)
    o=pr.run();R,D,T=o['Ranges'],o['Depths'],o['TL Grid']
    zi=np.abs(D-zr)<=50;ri=R>=R[-1]-50e3
    return -10*np.log10((10**(-T[np.ix_(zi,ri)]/10)).mean())
def case(i,st,dr,dz,npade,rho=1.0):
    p=pts[i];s=a.STATIONS[st];lat,lon=a.seventh_arc_point(p['arc_lat'],p['offset_nm'])
    t=env.extract_transect(lat,lon,s['lat'],s['lon'],dr_km=2.,z_grid=np.linspace(0,8000.,257))
    zs=float(np.clip(t['z_sofar_r'][0],10.,max(20.,float(t['depth_m'][0])-200.)))
    out=[]
    for z in (zs,10.):
        real=tl(t,t['depth_m'],z,s['z_r'],dr,dz,npade,rho);flat=tl(t,np.full_like(t['depth_m'],5000.),z,s['z_r'],dr,dz,npade,rho)
        out+=[real,flat,real-flat]
    print(p['id'],st,'dr',dr,'dz',dz,'np',npade,'rho',rho,'chan real %.2f flat %.2f loss %.2f | surf real %.2f flat %.2f loss %.2f'%tuple(out),flush=True)
if __name__=='__main__':
    for dr,dz,n in [(300,15,8),(150,10,8),(75,5,8)]:
        case(7,'HA08s',dr,dz,n)
    case(7,'HA08s',150,10,8,1.8)
