"""Independent early clock, smooth course/speed holds, WGS84 motion and published timing models."""
import numpy as np
from pyproj import Geod
import csv
from pathlib import Path
def read(stem):
    with open(stem+'.csv') as f:return list(csv.DictReader(f))
def save(stem,rows):
    with open(stem+'.csv','w') as f:
        w=csv.DictWriter(f,rows[0],lineterminator='\n');w.writeheader()
        for row in rows:w.writerow({k:'%.10f'%v if isinstance(v,(float,np.floating)) else v for k,v in row.items()})
M=read('measurements')
def col(k):return np.array([float(r[k] or 'nan') for r in M])
obs=col('raw_us')+col('adjust_us')
width=col('width_us')
R=np.isfinite(width)
clock=col('seconds')
g=Geod(ellps='WGS84')
rad=(96.3423,6.577);proxy=(95.7581,7.1558)
a=6378137.;e2=1-(1-1/298.257223563)**2
perth=np.array([-2368800.,4881100.,-3342000.])
C=299792458.;k=1852/3600
heights=[29500*.3048,32800*.3048,11470.115413384721]
def xyz(x,y,h):
    u=np.radians(x);v=np.radians(y);n=a/np.sqrt(1-e2*np.sin(v)**2)
    return np.stack([(n+h)*np.cos(u)*np.cos(v),(n+h)*np.sin(u)*np.cos(v),((1-e2)*n+h)*np.sin(v)],axis=-1)
def length(v):return np.linalg.norm(v,axis=-1)
def sat(t):
    # Hermite interpolation 18:25--19:40 UTC. t is seconds from 18:22:12.
    p=np.array([18136700.,38071800.,1148500.]);q=np.array([18145100.,38067000.,1206300.])
    u=np.array([1.88,-1.17,26.90]);v=np.array([1.89,-.92,-1.48])
    f=(np.asarray(t)[...,None]-168)/4500.
    return (1-f)**2*((1+2*f)*p+4500*f*u)+f**2*((3-2*f)*q+4500*(f-1)*v)
S=sat(clock);S0=length(S-perth)
def bto(p,h):
    return (length(S-xyz(*p,h))+S0)*2e6/C-495679
def bfo(p,h,az,kt):
    # Diagnostic at level flight, coarse affine interpolation of Table 9 satellite/AFC terms.
    x,y=p;u,v=np.radians(p);z=np.radians(az)
    e=np.sin(z)*k*kt;n=np.cos(z)*k*kt
    motion=np.stack([-e*np.sin(u)-n*np.cos(u)*np.sin(v),e*np.cos(u)-n*np.sin(u)*np.sin(v),n*np.cos(v)],axis=-1)
    pos=xyz(x,y,h);ground=xyz(x,y,0.)
    ideal=42164000*np.array([np.cos(np.radians(64.5)),np.sin(np.radians(64.5)),0])
    def ranges(dt):
        s=sat(clock+dt)
        return length(s-pos-motion*dt)-length(ideal-ground-motion*dt),length(s-perth)
    (b,c),(d,f)=ranges(.1),ranges(-.1)
    return 150+(11-3*(clock-195)/(1066-195))-(1646652500*(b-d)+3615152500*(c-f))/(.2*C)
def diff(x,y,to):
    az,_,dist=g.inv(*to,x,y)
    return dist/1852*np.array([np.sin(np.radians(az)),np.cos(np.radians(az))])
def move(xy,offset):
    return g.fwd(*xy,np.degrees(np.arctan2(*offset)),length(offset)*1852)[:2]
knots=np.array([0.,90.,180.,240.,300.,354.])
def basis(t):
    j=np.minimum(np.searchsorted(knots,t,side='right')-1,len(knots)-2)
    u=np.minimum(1,(t-knots[j])/np.diff(knots)[j]);u=u*u*(3-2*u)
    b=np.zeros((len(t),len(knots)));idx=np.arange(len(t))
    b[idx,j]=1-u;b[idx,j+1]=u
    return b
class Path:
    def __init__(self,step):
        t=np.unique(np.r_[np.arange(0,clock[-1],step),knots,clock])
        self.dt=np.diff(t)
        self.mat=basis(t[1:]-self.dt/2)
        self.at=np.searchsorted(t,clock)-1
        self.j=np.searchsorted(t,354.)-1
    def __call__(self,azimuths,speeds,h,offset):
        az=np.radians(self.mat@azimuths)
        ds=self.dt*k*(self.mat@speeds)
        dx=np.sin(az)*ds;dy=np.cos(az)*ds
        x0,y0=move(rad,offset)
        mid=np.radians(y0)+(np.cumsum(dy)-.5*dy)/6340000
        for _ in range(2):
            den=1-e2*np.sin(mid)**2
            db=dy/(a*(1-e2)/den**1.5+h)
            mid=np.radians(y0)+(np.cumsum(db)-.5*db)
        dl=dx/((a/np.sqrt(1-e2*np.sin(mid)**2)+h)*np.cos(mid))
        p=np.array([x0+np.degrees(np.cumsum(dl)),y0+np.degrees(np.cumsum(db))])
        return bto(p[:,self.at],h)-obs,diff(*p[:,self.j],proxy),p[:,self.at]
def pack(angles,speeds,h,offset,name,**extra):
    return dict(name=name,height_m=h,e_nm=offset[0],n_nm=offset[1],
         **{f'b{i}':v for i,v in enumerate(angles)},**{f'v{i}':v for i,v in enumerate(speeds)},**extra)
def unpack(r):
    return [np.array([float(r[g+str(i)]) for i in range(len(knots))]) for g in ('b','v')]+[float(r['height_m']),np.array([float(r[k]) for k in ('e_nm','n_nm')])]
def summary(params):
    fine=Path(.25)
    rows=[];res=[]
    for r in params:
        b,v,h,z=unpack(r)
        e,d,p=fine(b,v,h,z)
        f=bfo(p,h,basis(clock)@b,basis(clock)@v)-col('freq_Hz')
        score=lambda u:np.max(np.abs(u[R]/width[R]))
        e2=e.copy();e2[1]-=37.5
        ratios=e/width
        groups=np.array([np.mean(ratios[i]**2) for i in [[0,1],[2,3,4],[5,7]]])
        rows.append(dict(name=r['name'],height_m=h,start_nm=length(z),proxy_nm=length(d),r_score=score(e),
                   grouped_rms=np.sqrt(groups.mean()),clock_variant=score(e2),bias_plus20=score(e+20),bias_minus20=score(e-20),
                   peak_turn_dps=np.max(abs(1.5*np.diff(b)/np.diff(knots))),
                   peak_accel_mps2=np.max(abs(1.5*k*np.diff(v)/np.diff(knots))),
                   earliest_bfo_error_Hz=f[0],ordinary_peak_bfo_error_Hz=max(abs(f[[2,3,4,5,7]])),
                   **{'err'+str(i):n for i,n in enumerate(e)}))
        for j,t in enumerate(M):
            res.append(dict(name=r['name'],clock=t['clock'],lat=p[1,j],lon=p[0,j],BTO_resid_us=e[j],
                    BFO_resid_Hz=f[j],track=(basis(clock)@b)[j],speed=(basis(clock)@v)[j]))
    save('summary',rows);save('predictions',res)
if __name__=='__main__':summary(read('parameters'))
