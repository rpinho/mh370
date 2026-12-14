"""Horizontal reference imported verbatim. The vertical path is replaced."""
from model import *
from controls import independent
times=np.array([303.5,303.5+DT])
with open('angles.csv') as f:
    yaw={r['site']:DEG*float(r['yaw']) for r in csv.DictReader(f)}
delta,h_ref,velocity,v_ref=path('pchip','height',times)
lat=curve(recover(base),'pchip',times)[0][:,1]*DEG
def coefficients(name,h=h_ref):
    m0,n0=radii(lat,h_ref)
    m,n=radii(lat,h)
    # Rebuild both local components before transport, including height scale.
    p=recover(base)
    pts,speed=curve(p,'pchip',times)
    _,turn=inv(p[-1,:2],pts[:,0],pts[:,1])
    hor=DEG*(m*speed[:,1]+1j*n*speed[:,0]*np.cos(lat))/turn
    dest=place((delta,h,hor,np.zeros_like(h)), 'height',sites[name],yaw[name],False)
    fixed=[]
    co=[]
    for j in (0,1):
        loc=tuple(v[j:j+1] for v in dest)
        sat=state(j,'hermite')
        const,horizontal,_,vertical=radio(loc,sat)
        fixed.append((const+horizontal)[0])
        co.append(vertical[0])
    return np.array([fixed[0]-fixed[1],co[0],-co[1]])
def check_drop(name,h,v):
    p=recover(base)
    pos,rate=curve(p,'pchip',times)
    _,turn=inv(p[-1,:2],pos[:,0],pos[:,1])
    m,n=radii(lat,h)
    hor=DEG*(m*rate[:,1]+1j*n*rate[:,0]*np.cos(lat))/turn
    dest=place((delta,h,hor,v), 'height',sites[name],yaw[name],False)
    hz=[independent(tuple(x[j:j+1] for x in dest),state(j,'hermite'))[0] for j in (0,1)]
    return hz[0]-hz[1]
