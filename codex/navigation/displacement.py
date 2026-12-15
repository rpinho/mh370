"""Compare minimal net azimuth change under endpoint displacement caps."""
from navigation import *
with open('fit.csv') as f:
    rows=[r for r in csv.DictReader(f) if r['model']=='constant']
a=np.array([float(r['latS']) for r in rows])
hdg=np.array([180+float(r['reverse_azimuth']) for r in rows])
def direction(lon,lat,h,err,lim):
    def vec(y):
        az,_,d=geod.inv(arc(y,h,err),y,lon,lat)
        diff=abs((az-np.interp(-y,a,hdg)+180)%360-180)
        return d/1852,diff,az%360
    y0=minimize_scalar(lambda y:vec(y)[0],bounds=(lat-1,lat+1),method='bounded').x
    d0,diff,az=vec(y0)
    if d0>lim:
        return [d0,y0,az,None]
    endpts=[brentq(lambda y:vec(y)[0]-lim,y0,y) for y in [lat-1,lat+1]]
    # grid resolution less than 0.002 degrees, include limiting points 
    best=min(vec(y)[1] for y in np.linspace(*endpts,1001))
    return [d0,y0,az,best]
out=[]
with open('points.csv') as f:
    for p in csv.DictReader(f):
        x,y=float(p['lon']),float(p['lat'])
        for h in [0,5000,10000]:
            for err in [-60,0,60]:
                for lim in [15,25,27.5,40]:
                    val=direction(x,y,h,err,lim)
                    out.append([x,y,h,err,lim,*val])
                    if h==10000 and err==0 and lim==25:print(x,y,np.round(val,2))
save('displacement','lon lat h_m err_us cap_nm dmin_nm closest_lat closest_az_deg min_az_diff_deg',out)
