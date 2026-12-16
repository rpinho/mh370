# Referee's own integration: RK4, 1 h steps, winds linearly interpolated in time for the 6 h reference,
# scipy interpolators, WGS84 geodesic distances. No audit code imported.
import numpy as np, forcing
from scipy.interpolate import RegularGridInterpolator as RGI
from pyproj import Geod
z=forcing.load(); L=np.loadtxt('launch.csv',delimiter=',',skiprows=1)
g=Geod(ellps='WGS84')
oc=z['ocean'].astype(float); bad=(oc==-32768).any(-1); oc*=.0003051851; oc[bad]=np.nan
olat=np.linspace(-47,-13,oc.shape[1]); olon=np.linspace(60,122,oc.shape[2])
OC=RGI((z['t'],olat,olon),oc)
W=z['wind'].astype(float); y,x=z['y'],z['x']
if y[0]>y[-1]: y=y[::-1]; W=W[:,::-1]
tw=np.arange(460)*.25
blocks=[(0,96),(96,216),(216,340),(340,460)]
def unit(v):
    n=np.hypot(v[...,0],v[...,1])[...,None]; return v/np.where(n==0,1,n)
Wm=np.stack([W[a:b].mean(0) for a,b in blocks]); Um=np.stack([unit(W[a:b]).mean(0) for a,b in blocks])
I6=RGI((tw,y,x),W);
Im=[RGI((y,x),m) for m in Wm]; Iu=[RGI((y,x),m) for m in Um]
def blk(t):
    k=min(int(t*4+1e-9),459); return next(i for i,(a,b) in enumerate(blocks) if a<=k<b)
c,s=np.cos(np.radians(20)),np.sin(np.radians(20))
def rot(v): return np.stack([v[...,0]*c-v[...,1]*s,v[...,0]*s+v[...,1]*c],-1)
def vel(t,p,mode,interp6=True):
    q=np.stack([p[:,1],p[:,0]],-1)
    tt=min(t,tw[-1]) if interp6 else tw[min(int(t*4+1e-9),459)]
    w6=I6(np.column_stack([np.full(len(p),tt),q])); b=blk(t)
    wm=Im[b](q); um=Iu[b](q)
    base={'6h':w6,'nm':w6,'mn':w6,'bm_nm':wm,'bm_mn':wm,'lin6':w6,'linm':wm}[mode]
    ex={'6h':unit(w6),'nm':unit(wm),'mn':um,'bm_nm':unit(wm),'bm_mn':um,'lin6':0*w6,'linm':0*w6}[mode]
    v=OC(np.column_stack([np.full(len(p),t),q]))+.012*base+.10*rot(ex)
    d=v*86400/111195.0802; d[:,0]/=np.cos(np.radians(p[:,1])); return d
def run(mode,dt=1/24,interp6=True):
    p=np.column_stack([L[:,1],-L[:,0]]).astype(float); out={}
    n=int(round(115/dt))
    for i in range(n):
        t=i*dt
        k1=vel(t,p,mode,interp6);k2=vel(t+dt/2,p+dt/2*k1,mode,interp6);k3=vel(t+dt/2,p+dt/2*k2,mode,interp6);k4=vel(min(t+dt,114.9999),p+dt*k3,mode,interp6)
        p=p+dt/6*(k1+2*k2+2*k3+k4)
        d=round((i+1)*dt,6)
        if d in (30,60,90,115): out[d]=p.copy()
    return out
def dist(a,b): return g.inv(a[:,0],a[:,1],b[:,0],b[:,1])[2]/1000
for interp6 in (True,False):
    R={m:run(m,interp6=interp6) for m in ['6h','nm','mn','bm_nm','bm_mn','lin6','linm']}
    print('winds time-interpolated' if interp6 else 'winds piecewise-constant 6 h')
    for d in (30,60,90,115):
        a=dist(R['6h'][d],R['nm'][d]); b=dist(R['6h'][d],R['mn'][d])
        a2=dist(R['6h'][d],R['bm_nm'][d]); b2=dist(R['6h'][d],R['bm_mn'][d])
        lin=dist(R['lin6'][d],R['linm'][d])
        print(f' day {d}: base6h unit-of-mean {np.nanmedian(a):.1f} km vs mean-of-units {np.nanmedian(b):.1f} km, closer {int((b<a).sum())}/31 | base monthly {np.nanmedian(a2):.1f} vs {np.nanmedian(b2):.1f}, closer {int((b2<a2).sum())}/31 | linear-only 6h vs monthly wind {np.nanmedian(lin):.1f} km (max {np.nanmax(lin):.0f}) nan {int(np.isnan(a).sum())}')

for dt in (1/4,1/8,1/24,1/48,1/96):
    R={m:run(m,dt=dt,interp6=False) for m in ['6h','nm','mn']}
    a=dist(R['6h'][115],R['nm'][115]); b=dist(R['6h'][115],R['mn'][115])
    print(f'dt {dt*24:.2f} h: unit-of-mean {np.median(a):.1f} vs mean-of-units {np.median(b):.1f} km, closer {int((b<a).sum())}/31',flush=True)
    if dt<1/4: print('   median move of 6h-reference endpoint vs previous dt: %.1f km (max %.0f)'%(np.median(dist(R['6h'][115],prev)),dist(R['6h'][115],prev).max()))
    prev=R['6h'][115]
