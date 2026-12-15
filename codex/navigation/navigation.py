"""Independent timing-only range test using Ashton et al. (2015) Tables 2/4/6."""
import numpy as np
import pyproj
from scipy.optimize import least_squares, brentq, minimize_scalar
import csv
geod=pyproj.Geod(ellps='WGS84')
xyz=pyproj.Transformer.from_crs(4979,4978,always_xy=True)
perth=np.array([-2368.8,4881.1,-3342.0])
# Time of transmissions, seconds after 19:00 UTC, including next UTC day.
t=np.array([2463,6065,9687,13282,18660,19169])
bto=np.array([11500,11740,12780,14540,18040,23000-4600])
# Satellite position and velocity at nearest tabulated epoch, km and km/s
s0=np.array([[18145.1,38067.0,1206.3,.00189,-.00092,-.00148],
[18152.1,38064.0,1159.7,.00200,-.00077,-.02422],
[18159.5,38061.3,1033.8,.00212,-.00076,-.04531],
[18167.2,38058.3,837.2,.00211,-.00096,-.06331],
[18177.5,38051.7,440,.0016,-.00151,-.08188],
[18178.4,38050.8,390.5,.0015,-.00158,-.08321]])
sat=s0[:,:3]+s0[:,3:]*(t-[2400,6000,9600,13200,18600,19200])[:,None]
bias=-495679
c=.299792458 # km/microsecond
ranges=(bto-bias)*c/2-np.linalg.norm(sat-perth,axis=1)
def ecef(lon,lat,h):
    return np.stack(xyz.transform(lon,lat,h),axis=-1)/1000
def arc(lat,h=10000,err=0):
    return brentq(lambda lon: np.linalg.norm(ecef(lon,lat,h)-sat[-1])-ranges[-1]-err*c/2,65,140)
def cross(lon,lat,h=10000,err=0):
    # nearest WGS84 surface distance to 7th arc, restricted to southern sector
    d=minimize_scalar(lambda p:geod.inv(lon,lat,arc(p,h,err),p)[2],bounds=(-42,-22),method='bounded')
    assert d.success
    return np.sign(lon-arc(lat,h,err))*d.fun/1000
def endpoint(lat,mode):
    lon=arc(lat)
    def model(pars):
        az,k=pars[:2]
        dt=t[-1]-t
        if mode=='speed':
            k=k+pars[2]*dt/(2*dt[0]) # linear trend in instantaneous knots
        if mode=='slow':
            # last 509 s ground speed 15% slower
            dt=dt-.15*np.minimum(dt,509)
        x,y,_=geod.fwd(np.full(6,lon),np.full(6,lat),np.full(6,az),dt*k*1852/3600)
        residual=np.linalg.norm(ecef(x,y,np.full(6,10000))-sat,axis=1)-ranges
        return residual[:-1],x[0],y[0]
    def fit(init):
        p=[init,460]; l=[-65,300]; u=[85,540]
        if mode=='speed':p.append(0);l.append(-40);u.append(40)
        return least_squares(lambda q:model(q)[0],p,bounds=(l,u),xtol=1e-11,ftol=1e-11)
    res=min(map(fit,[-30,10,55]),key=lambda z:z.cost)
    assert res.success
    r,x,y=model(res.x)
    return [mode,-lat,lon,*res.x[:2],res.x[2] if mode=='speed' else 0,x,y,np.sqrt(np.mean(r*r)),max(abs(r)),*r]
def save(name,cols,data):
    with open(name+'.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow(cols.split());w.writerows(data)
if __name__=='__main__':
    print('range km',ranges)
    assert abs(np.linalg.norm(np.array([18122.9,38080,828.5])-perth)-39236.1)<.15
    pts=[(92.8,-35.6),(92.6,-34.7),(91.8,-35.3),(91.25,-35.68),(91.27,-35.68),(92.34,-35.94),(92.78,-35.61),(92.230,-36.020),(92.671,-35.697),(91.240,-35.697),(92.435,-35.87045),(92.644,-35.717)]
    rows=[]
    for lon,lat in pts:
        d=[cross(lon,lat,h,e) for h in [0,5000,10000] for e in [-60,0,60]]
        rows.append([lon,lat,arc(lat),d[7],min(d),max(d),*d]);print('point',np.round(rows[-1][:6],3))
    save('points','lon lat arc_lon central_km min_km max_km h0_m60 h0_zero h0_p60 h5_m60 h5_zero h5_p60 h10_m60 h10_zero h10_p60',rows)
    save('arc','latitude longitude',[(lat,arc(lat)) for lat in np.linspace(-42,-22,2001)])
    rows=[]
    for mode in ['constant','speed','slow']:
        ps=[endpoint(-i/10,mode) for i in range(270,401)]
        rows+=ps
        print(mode,'best',np.round(min(ps,key=lambda z:z[8])[1:],3))
        print('RMS km 30,32,34,35,36,38,40',np.round([z[8] for z in ps if z[1] in (30,32,34,35,36,38,40)],2))
    save('fit','model latS lonE reverse_azimuth speed_knots early_speed_delta first_lon first_lat rms_km max_km t1941 t2041 t2141 t2241 t0011',rows)
